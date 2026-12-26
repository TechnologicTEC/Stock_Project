# Twenty S&P 400 member months worked out by hand (S21 to S40)

These are entries 21 to 40 of the sample in `research/reviews/market_caps/results/sample.json`. The work
followed `research/reviews/market_caps/by_hand_rule.md`, step by step, from the raw files on disk. No code of
the lab's and none of the review's own reader was used, no source was called and no return was computed.

- Acceptance times are SEC's, in UTC.
- "Classes: no class tag" is weak evidence by itself: SEC's facts files leave out counts tagged by class.
  The stronger sign is that a single untagged cover count exists and sits beside the average.
- `cover_page_on_disk` in the JSON file means the first page of the report the count came from. It is false
  for all 20, so no count here was read a second time from its own report.
- The size line uses averages known by the as-of day. Fourth quarters often have none on disk.

## S21 AMKR, 2021-10-29

- Company: number 0001047127, AMKOR TECHNOLOGY, INC. on the day (raw/edgar/submissions). SEC's list of 20211001 gives the ticker AMKR the same number (AMKOR TECHNOLOGY, INC.). It is the member.
- Count (raw/edgar/companyfacts): cover page, 244,525,131, for 2021-10-22, 10-Q filed 2021-10-29, accession 0001047127-21-000043, accepted 2021-10-29T20:53:09.000Z. Age 7 days.
- The other source: balance sheet 244,190,000 for 2021-09-30, filed 2021-10-29, accession 0001047127-21-000043.
- Size: 1.001 of the cover count before it (244,343,710, 2021-07-23); 1.002 of the newest known quarterly average (244,100,000, to 2021-09-30).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- Timing: accepted 2021-10-29T20:53:09Z, which is 16:53 in New York, after the 16:00 close. It is filed on the as-of day, so the written rule admits it, but it was not public at the close used. The count public at the close was 244,343,710 (2021-07-23, filed 2021-07-30), which gives $5.356bn, 0.07% lower.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 21.92 (bars either side 22.14 on 2021-10-28, 22.85 on 2021-11-01; second pull 21.92).
- Figure: 244,525,131 x 1 x 21.92 = $5.3600bn; the lab's is $5.3600bn; ratio 1.000000.

**Verdict: agrees.** The 10-Q was accepted at 16:53 New York time on the as-of day, 53 minutes after the close. The count before it gives a figure 0.07% lower.

## S22 TNDM, 2022-02-28

- Company: number 0001438133, TANDEM DIABETES CARE INC on the day (raw/edgar/submissions). SEC's list of 20220201 gives the ticker TNDM the same number (TANDEM DIABETES CARE INC). It is the member.
- Count (raw/edgar/companyfacts): cover page, 63,872,310, for 2022-02-17, 10-K filed 2022-02-22, accession 0001438133-22-000021, accepted 2022-02-22T21:11:09.000Z. Age 11 days.
- The other source: balance sheet 63,833,000 for 2021-12-31, filed 2022-02-22, accession 0001438133-22-000021.
- Size: 1.005 of the cover count before it (63,532,716, 2021-10-29); 1.003 of the newest known quarterly average (63,650,000, to 2021-12-31).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- The typed list has a 1-for-10 reverse split on 2017-10-10, years before the count.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 112.63 (bars either side 112.43 on 2022-02-25, 112.96 on 2022-03-01; second pull 112.63).
- Figure: 63,872,310 x 1 x 112.63 = $7.1939bn; the lab's is $7.1939bn; ratio 1.000000.

**Verdict: agrees.** Nothing in doubt.

## S23 HLNE, 2026-10-30

- Company: number 0001433642, Hamilton Lane INC on the day (raw/edgar/submissions). SEC's list of 20261008 gives the ticker HLNE the same number (Hamilton Lane INC). It is the member.
- Count: the facts file (raw/edgar/companyfacts) has no cover row and no basic average. Its one balance-sheet row is 0, for 2017-03-05. The company tags each class separately, and the facts file drops such rows.
- On the day: SEC's filing list has the 10-Q for 2026-06-30, accession 0001433642-26-000042, accepted 2026-08-04T20:14:27Z. It would hold the count known on the day. It is not on disk.
- After the day: the first page of the 10-Q filed 2026-11-03 (raw/edgar_phase1/filings_read/CIK0001433642_0001433642-26-000056_hlne-20260930.htm) gives 43,993,851 class A and 11,761,471 class B on 2026-10-30, together 55,755,322. The filing came four days after the as-of day, so it is a look ahead and only shows the size.
- Classes: more than one. Class B has no share in earnings (the 10-Q's words on earnings per share), but its holders own units of the operating company that convert to class A. The report adds 12,280,789 for class B and C units. So the whole company is about both classes added up, and class A alone would be about a fifth short.
- Close: 83.91 (bars either side 85.66 and 87.84; second pull 83.91). No split on disk.
- Figure, for size only: 55,755,322 x 83.91 = $4.678bn. Class A alone would give $3.692bn.
- The call: `share_class_rulings.csv` rules the name "no market cap" because it found no average count to test the sum against. The lab followed that. The ruling's reason is right about the facts file but not about the report, which prints a class A average of 41,170,946. The sum is 1.354 times that average, because the average leaves class B out, so the lab's test of the sum would still not pass. The call is cautious and is the right one under the rule. By the ruling table it costs 27 member months, and the two covers would give a usable figure if each report were read.

**Verdict: could not be checked.** No market cap is what the ruling says, and that call was followed. The count known on the day (10-Q filed 2026-08-04) is not on disk. A count dated the as-of day but filed 2026-11-03 would give about $4.68bn.

## S24 THO, 2021-07-30

- Company: number 0000730263, THOR INDUSTRIES INC on the day (raw/edgar/submissions). SEC's list of 20210705 gives the ticker THO the same number (THOR INDUSTRIES INC). It is the member.
- Count (raw/edgar/companyfacts): cover page, 55,366,241, for 2021-05-28, 10-Q filed 2021-06-08, accession 0000730263-21-000008, accepted 2021-06-08T10:36:22.000Z. Age 63 days.
- The other source: the facts file has no balance-sheet count.
- Size: 1.000 of the cover count before it (55,366,241, 2021-02-28); 1.000 of the newest known quarterly average (55,366,241, to 2021-04-30).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- The cover count is 55,366,241 in the reports filed 2020-12-08, 2021-03-09 and 2021-06-08. The average is the same number in both later quarters, so it is a steady count and not a stale one.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 118.36 (bars either side 117.75 on 2021-07-29, 118.2 on 2021-08-02; second pull 118.36).
- Figure: 55,366,241 x 1 x 118.36 = $6.5531bn; the lab's is $6.5531bn; ratio 1.000000.

**Verdict: agrees.** The same count is on the cover of three reports running; the averages bear it out.

## S25 TXNM, 2017-03-31

- Company: number 0001108426, PNM RESOURCES INC on the day (raw/edgar/submissions). SEC's dated ticker lists do not reach back to this day. It is the member.
- Count (raw/edgar/companyfacts): cover page, 79,653,624, for 2017-02-21, 10-K filed 2017-02-28, accession 0001108426-17-000006, accepted 2017-02-28T21:51:16.000Z. Age 38 days.
- The other source: balance sheet 79,653,624 for 2016-12-31, filed 2017-02-28, accession 0001108426-17-000006.
- Size: 1.000 of the cover count before it (79,653,624, 2016-10-21); 0.999 of the newest known quarterly average (79,750,000, to 2016-09-30).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- Alpaca's typed list has the rename PNM to TXNM on 2024-08-05, same cusip. The cover count is 79,653,624 in all five newest reports; the averages (79.75m to 79.77m) bear it out.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 37.0 (bars either side 37.0 on 2017-03-30, 37.1 on 2017-04-03; second pull does not cover the day).
- Figure: 79,653,624 x 1 x 37.0 = $2.9472bn; the lab's is $2.9472bn; ratio 1.000000.

**Verdict: agrees.** The company was PNM Resources on the day; same company number.

## S26 RGLD, 2019-04-30

- Company: number 0000085535, ROYAL GOLD INC on the day (raw/edgar/submissions). SEC's dated ticker lists do not reach back to this day. It is the member.
- Count (raw/edgar/companyfacts): cover page, 65,516,940, for 2019-01-31, 10-Q filed 2019-02-07, accession 0001558370-19-000420, accepted 2019-02-06T23:16:49.000Z. Age 89 days.
- The other source: balance sheet 65,396,339 for 2018-12-31, filed 2019-02-07, accession 0001558370-19-000420.
- Size: 1.000 of the cover count before it (65,509,128, 2018-10-25); 1.002 of the newest known quarterly average (65,395,457, to 2018-12-31).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 87.06 (bars either side 86.83 on 2019-04-29, 84.45 on 2019-05-01; second pull does not cover the day).
- Figure: 65,516,940 x 1 x 87.06 = $5.7039bn; the lab's is $5.7039bn; ratio 1.000000.

**Verdict: agrees.** Nothing in doubt.

## S27 NBIX, 2024-01-31

- Company: number 0000914475, NEUROCRINE BIOSCIENCES INC on the day (raw/edgar/submissions). SEC's list of 20240105 gives the ticker NBIX the same number (NEUROCRINE BIOSCIENCES INC). It is the member.
- Count (raw/edgar/companyfacts): cover page, 98,251,923, for 2023-10-25, 10-Q filed 2023-10-31, accession 0000914475-23-000073, accepted 2023-10-31T11:02:45.000Z. Age 98 days.
- The other source: balance sheet 98,200,000 for 2023-09-30, filed 2023-10-31, accession 0000914475-23-000073.
- Size: 1.006 of the cover count before it (97,652,450, 2023-07-26); 1.004 of the newest known quarterly average (97,900,000, to 2023-09-30).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 139.77 (bars either side 142.06 on 2024-01-30, 142.45 on 2024-02-01; second pull 139.77).
- Figure: 98,251,923 x 1 x 139.77 = $13.7327bn; the lab's is $13.7327bn; ratio 1.000000.

**Verdict: agrees.** Nothing in doubt.

## S28 NYT, 2026-05-29

- Company: number 0000071691, NEW YORK TIMES CO on the day (raw/edgar/submissions). SEC's list of 20260421 gives the ticker NYT the same number (NEW YORK TIMES CO). It is the member.
- Count (raw/edgar/companyfacts): quarter's average, 162,040,000, for 2026-03-31, 10-Q filed 2026-05-06, accession 0000071691-26-000025, accepted 2026-05-06T19:20:32.000Z. Age 59 days.
- Size: 0.994 of the quarterly average before it on disk (163,022,000, to 2025-09-30).
- Classes: more than one; the ruling is "add the classes up". The report's own first page is not on disk.
- Class A and B covers on disk for other dates, over the same report's quarterly average: 2015-10-27, 161,890,876 over 165,052,000 = 0.981; 2021-04-30, 167,860,955 over 167,647,000 = 1.001; 2026-10-30, 159,905,346 over 161,321,000 = 0.991.
- An ordinary count: none. The facts file has no cover row and no balance-sheet row at all, because the company files each class separately.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 75.21 (bars either side 75.0 on 2026-05-28, 76.21 on 2026-06-01; second pull 75.21).
- Figure: 162,040,000 x 1 x 75.21 = $12.1870bn; the lab's is $12.1870bn; ratio 1.000000.

**Verdict: agrees.** The average covers classes A and B, and is within 2% of the covers' sum on the three reports on disk.

## S29 COLM, 2026-06-30

- Company: number 0001050797, COLUMBIA SPORTSWEAR CO on the day (raw/edgar/submissions). SEC's list of 20260421 gives the ticker COLM the same number (COLUMBIA SPORTSWEAR CO). It is the member.
- Count (raw/edgar/companyfacts): cover page, 51,140,792, for 2026-04-24, 10-Q filed 2026-05-07, accession 0001050797-26-000089, accepted 2026-05-07T20:19:21.000Z. Age 67 days.
- The other source: balance sheet 51,141,000 for 2026-03-31, filed 2026-05-07, accession 0001050797-26-000089.
- Size: 0.977 of the cover count before it (52,351,552, 2026-02-13); 0.972 of the newest known quarterly average (52,627,000, to 2026-03-31).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- The count fell from 52,351,552 (2026-02-13) to 51,140,792 (2026-04-24), 0.977 of the count before. The balance sheet shows the same fall (53,495,000 to 51,141,000).
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 61.82 (bars either side 61.64 on 2026-06-29, 63.69 on 2026-07-01; second pull 61.82).
- Figure: 51,140,792 x 1 x 61.82 = $3.1615bn; the lab's is $3.1615bn; ratio 1.000000.

**Verdict: agrees.** Nothing in doubt; the count is falling.

## S30 HLI, 2025-08-29

- Company: number 0001302215, HOULIHAN LOKEY, INC. on the day (raw/edgar/submissions). SEC's list of 20250819 gives the ticker HLI the same number (HOULIHAN LOKEY, INC.). It is the member.
- Count (raw/edgar/companyfacts): quarter's average, 66,244,178, for 2025-06-30, 10-Q filed 2025-08-05, accession 0001302215-25-000092, accepted 2025-08-05T20:38:06.000Z. Age 60 days.
- Size: 1.006 of the quarterly average before it on disk (65,831,122, to 2024-12-31).
- Classes: more than one; the ruling is "add the classes up". The report's own first page is not on disk.
- Class A and B on the cover of the 10-K filed 2025-05-15 (raw/edgar_phase1/filings_read/CIK0001302215_0001302215-25-000024_hli-20250331_htm.xml.gz): 53,789,857 + 16,003,904 = 69,793,761 on 2025-05-12, 109 days old on the as-of day. That is 1.0536 times the average used, and gives $13.906bn.
- Why: unvested restricted stock is on the cover but not in the basic average. The same 10-Q gives 2,643,792 for it (WeightedAverageNumberOfSharesRestrictedStock, by the treasury method).
- An ordinary count: the facts file has no cover row, and its only balance-sheet count is 587,866 for 2015-03-31, from before the listing.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 199.25 (bars either side 200.74 on 2025-08-28, 196.24 on 2025-09-02; second pull 199.25).
- Figure: 66,244,178 x 1 x 199.25 = $13.1992bn; the lab's is $13.1992bn; ratio 1.000000.

**Verdict: agrees, with a doubt.** The average leaves out unvested restricted shares. The covers' sum public on the day, 69,793,761, gives $13.91bn, 5.4% more.

## S31 CONE, 2018-09-28

- Company: number 0001553023, CyrusOne Inc. on the day (raw/edgar/submissions). SEC's dated ticker lists do not reach back to this day. It is the member.
- Count (raw/edgar/companyfacts): cover page, 99,115,002, for 2018-07-25, 10-Q filed 2018-08-02, accession 0001553023-18-000108, accepted 2018-08-01T22:49:05.000Z. Age 65 days.
- The other source: balance sheet 99,114,112 for 2018-06-30, filed 2018-08-02, accession 0001553023-18-000108.
- Size: 1.000 of the cover count before it (99,114,479, 2018-04-25); 1.005 of the newest known quarterly average (98,600,000, to 2018-06-30).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- After the count: SEC's filing list has an 8-K on 2018-08-30, a 424B5 on 2018-09-25 and a 424B2 on 2018-09-27 (not on disk). The 10-Q filed 2018-11-01 shows 105,834,067 shares on 2018-09-30, and new issues of 9.7m in nine months against 3.0m in six. The Q3 average is only 98.8m, so the shares came late in the quarter. Whether they were out on 2018-09-28 cannot be told from disk. No periodic report showed them by the day.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 63.4 (bars either side 62.02 on 2018-09-27, 63.6 on 2018-10-01; second pull does not cover the day).
- Figure: 99,115,002 x 1 x 63.4 = $6.2839bn; the lab's is $6.2839bn; ratio 1.000000.

**Verdict: agrees.** The newest count filed by the day, but a share sale in the last days of September took the count to 105,834,067 by 2018-09-30, 6.8% more.

## S32 OVV, 2024-04-30

- Company: number 0001792580, Ovintiv Inc. on the day (raw/edgar/submissions). SEC's list of 20240401 gives the ticker OVV the same number (Ovintiv Inc.). It is the member.
- Count (raw/edgar/companyfacts): cover page, 269,515,124, for 2024-02-16, 10-K filed 2024-02-27, accession 0000950170-24-021368, accepted 2024-02-27T22:09:46.000Z. Age 74 days.
- The other source: balance sheet 271,700,000 for 2023-12-31, filed 2024-02-27, accession 0000950170-24-021368.
- Size: 0.988 of the cover count before it (272,902,413, 2023-10-27); 0.985 of the newest known quarterly average (273,700,000, to 2023-09-30).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- The one step in the price ratio is 2020-01-27 (1-for-5, on the move from Encana), four years before the count.
- The rise from 244.5m to 273.9m shares in mid 2023 is already in the counts before this one.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 51.32 (bars either side 53.51 on 2024-04-29, 50.73 on 2024-05-01; second pull 51.32).
- Figure: 269,515,124 x 1 x 51.32 = $13.8315bn; the lab's is $13.8315bn; ratio 1.000000.

**Verdict: agrees.** Nothing in doubt.

## S33 CGNX, 2018-10-31

- Company: number 0000851205, COGNEX CORP on the day (raw/edgar/submissions). SEC's dated ticker lists do not reach back to this day. It is the member.
- Count (raw/edgar/companyfacts): cover page, 172,191,187, for 2018-09-30, 10-Q filed 2018-10-29, accession 0000851205-18-000016, accepted 2018-10-29T20:07:32.000Z. Age 31 days.
- The other source: balance sheet 172,948,000 for 2018-04-01, filed 2018-04-30, accession 0000851205-18-000007.
- Size: 1.001 of the cover count before it (172,032,044, 2018-07-01); 1.000 of the newest known quarterly average (172,189,000, to 2018-09-30).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- The 2-for-1 split was on 2017-12-04, before the count.
- Odd: the 10-K filed 2018-02-15 gives CommonStockSharesOutstanding of 85,939,000 at 2017-12-31, which is the 2016-12-31 value of the year before, before the split. The 10-Q filed 2018-04-30 gives 173,507,000 for the same day. The cover count (173,551,058 on 2018-01-28) is newer, so a newest-by-day rule does not reach it.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 42.84 (bars either side 41.97 on 2018-10-30, 46.37 on 2018-11-01; second pull does not cover the day).
- Figure: 172,191,187 x 1 x 42.84 = $7.3767bn; the lab's is $7.3767bn; ratio 1.000000.

**Verdict: agrees.** The count is after the 2017 split. The balance-sheet tag holds a pre-split figure at 2017-12-31, not used here.

## S34 WSO, 2019-09-30

- Company: number 0000105016, WATSCO INC on the day (raw/edgar/submissions). SEC's dated ticker lists do not reach back to this day. It is the member.
- Count (raw/edgar/companyfacts): quarter's average, 34,435,099, for 2019-06-30, 10-Q filed 2019-08-08, accession 0001193125-19-217026, accepted 2019-08-08T21:23:13.000Z. Age 92 days.
- Size: 1.001 of the quarterly average before it on disk (34,388,117, to 2019-03-31).
- Classes: more than one; the ruling is "add the classes up". The report's own first page is not on disk.
- Common and class B covers on disk for other dates, over the same report's quarterly average: 2015 (filed for 2015-09-30), 35,284,075 over 32,458,906 = 1.087; 2021-05-03, 38,681,094 over 35,179,521 = 1.100; 2026-11-03, 41,350,087 over 38,546,977 = 1.073.
- Why: the 2026 10-Q sets earnings 'allocated to restricted common stock' apart from the basic average. The cover of the 10-Q for 2019-06-30 is not on disk, so the exact 2019 shortfall could not be checked.
- An ordinary count: none in the facts file (no cover row, no balance-sheet row).
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 169.18 (bars either side 166.53 on 2019-09-27, 164.14 on 2019-10-01; second pull does not cover the day).
- Figure: 34,435,099 x 1 x 169.18 = $5.8257bn; the lab's is $5.8257bn; ratio 1.000000.

**Verdict: agrees, with a doubt.** The average leaves out unvested restricted shares. On the 2015, 2021 and 2026 reports on disk the two classes add to 1.07 to 1.10 times the average, so all the shares together would probably give 7% to 10% more.

## S35 SEDG, 2021-05-28

- Company: number 0001419612, SOLAREDGE TECHNOLOGIES, INC. on the day (raw/edgar/submissions). SEC's list of 20210504 gives the ticker SEDG the same number (SOLAREDGE TECHNOLOGIES, INC.). It is the member.
- Count (raw/edgar/companyfacts): cover page, 51,976,195, for 2021-05-01, 10-Q filed 2021-05-04, accession 0001178913-21-001589, accepted 2021-05-04T15:10:14.000Z. Age 27 days.
- The other source: balance sheet 51,966,175 for 2021-03-31, filed 2021-05-04, accession 0001178913-21-001589.
- Size: 1.008 of the cover count before it (51,581,559, 2021-02-10); 1.005 of the newest known quarterly average (51,726,998, to 2021-03-31).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 258.01 (bars either side 256.56 on 2021-05-27, 248.47 on 2021-06-01; second pull 258.01).
- Figure: 51,976,195 x 1 x 258.01 = $13.4104bn; the lab's is $13.4104bn; ratio 1.000000.

**Verdict: agrees.** Nothing in doubt.

## S36 ASB, 2025-08-29

- Company: number 0000007789, ASSOCIATED BANC-CORP on the day (raw/edgar/submissions). SEC's list of 20250819 gives the ticker ASB the same number (ASSOCIATED BANC-CORP). It is the member.
- Count (raw/edgar/companyfacts): cover page, 165,848,030, for 2025-07-25, 10-Q filed 2025-07-29, accession 0000007789-25-000116, accepted 2025-07-29T20:18:35.000Z. Age 35 days.
- The other source: balance sheet 165,778,220 for 2025-06-30, filed 2025-07-29, accession 0000007789-25-000116.
- Size: 1.000 of the cover count before it (165,809,595, 2025-04-25); 1.006 of the newest known quarterly average (164,936,000, to 2025-06-30).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- SEC's list shows three preferred issues beside the common share (ASBA, ASB-PE, ASB-PF). The key ASB is the common share, and the count is within 0.6% of the common share's average.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 26.97 (bars either side 27.01 on 2025-08-28, 26.33 on 2025-09-02; second pull 26.97).
- Figure: 165,848,030 x 1 x 26.97 = $4.4729bn; the lab's is $4.4729bn; ratio 1.000000.

**Verdict: agrees.** Nothing in doubt.

## S37 LEA, 2020-09-30

- Company: number 0000842162, LEAR CORP on the day (raw/edgar/submissions). SEC's dated ticker lists do not reach back to this day. It is the member.
- Count (raw/edgar/companyfacts): cover page, 59,943,580, for 2020-07-31, 10-Q filed 2020-08-04, accession 0000842162-20-000044, accepted 2020-08-04T13:13:08.000Z. Age 61 days.
- The other source: the facts file has no balance-sheet count.
- Size: 1.000 of the cover count before it (59,919,614, 2020-05-05); 0.997 of the newest known quarterly average (60,102,925, to 2020-07-04).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 109.05 (bars either side 108.01 on 2020-09-29, 113.11 on 2020-10-01; second pull does not cover the day).
- Figure: 59,943,580 x 1 x 109.05 = $6.5368bn; the lab's is $6.5368bn; ratio 1.000000.

**Verdict: agrees.** Nothing in doubt.

## S38 SAIL, 2021-12-31

- Company: number 0001627857, Sailpoint Technologies Holdings, Inc. on the day (raw/edgar/submissions). SEC's list of 20211201 gives the ticker SAIL the same number (Sailpoint Technologies Holdings, Inc.). It is the member.
- Count (raw/edgar/companyfacts): cover page, 93,263,655, for 2021-11-03, 10-Q filed 2021-11-09, accession 0001627857-21-000102, accepted 2021-11-09T21:30:31.000Z. Age 58 days.
- The other source: balance sheet 93,234,000 for 2021-09-30, filed 2021-11-09, accession 0001627857-21-000102.
- Size: 1.003 of the cover count before it (92,942,032, 2021-08-04); 1.002 of the newest known quarterly average (93,032,000, to 2021-09-30).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- The typed list has the cash merger of this company on 2022-08-16 at $65.25.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 48.34 (bars either side 48.85 on 2021-12-30, 47.42 on 2022-01-03; second pull 48.34).
- Figure: 93,263,655 x 1 x 48.34 = $4.5084bn; the lab's is $4.5084bn; ratio 1.000000.

**Verdict: agrees.** The price file stops on 2022-08-15, so it is the company taken private in 2022.

## S39 PRSP, 2018-08-31

- Company: number 0001724670, Perspecta Inc. on the day (raw/edgar_phase1/submissions). SEC's dated ticker lists do not reach back to this day. It is the member.
- Count (raw/edgar_phase1/companyfacts): cover page, 165,730,534, for 2018-08-09, 10-Q filed 2018-08-14, accession 0001724670-18-000022, accepted 2018-08-14T21:13:45.000Z. Age 22 days.
- The other source: balance sheet 165,698,525 for 2018-06-30, filed 2018-08-14, accession 0001724670-18-000022.
- Size: no earlier cover count in the facts file; 1.000 of the newest known quarterly average (165,700,000, to 2018-06-30).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- The count before it is on the cover of the 10-K filed 2018-06-29 (raw/edgar_phase1/filings_read/CIK0001724670_0001724670-18-000008_usps10-k.htm): 165,698,525 on 2018-06-20. The facts file has no row for that cover. The 142,430,000 average for the 2017 quarter is from before the merger that made the company.
- The typed list has the company's own cash merger on 2021-05-06 at $29.35.
- Odd: from the 10-Q filed 2018-11-14 on, some CommonStockSharesOutstanding rows are 0 (2018-09-30, 2018-12-31). They are filed after the as-of day and a newer cover count stands beside each.
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 23.26 (bars either side 22.96 on 2018-08-30, 24.05 on 2018-09-04; second pull does not cover the day).
- Figure: 165,730,534 x 1 x 23.26 = $3.8549bn; the lab's is $3.8549bn; ratio 1.000000.

**Verdict: agrees.** The count beside it on the first 10-K, which is on disk, is 0.02% lower.

## S40 LSTR, 2022-03-31

- Company: number 0000853816, LANDSTAR SYSTEM INC on the day (raw/edgar/submissions). SEC's list of 20220301 gives the ticker LSTR the same number (LANDSTAR SYSTEM INC). It is the member.
- Count (raw/edgar/companyfacts): cover page, 37,294,677, for 2022-02-11, 10-K filed 2022-02-18, accession 0001193125-22-046673, accepted 2022-02-18T21:35:34.000Z. Age 48 days.
- The other source: the facts file has no balance-sheet count.
- Size: 0.979 of the cover count before it (38,108,586, 2021-10-18).
- Classes: no class tag in the facts and no row in the rulings table. The report's first page is not on disk, so the cover was not read.
- No quarterly average from 2021 is on disk. The annual average for 2021 is 38,235,000, from a 10-K filed 2024-02-26 (count over it 0.975), and issued less treasury shares at 2021-12-25 is 68,232,975 - 30,539,235 = 37,693,740 (0.989).
- Split: none; close over split-adjusted close is 1.0 on every bar from the count's day to the as-of day, and the typed list has none between them.
- Close: 150.83 (bars either side 155.32 on 2022-03-30, 139.82 on 2022-04-01; second pull 150.83).
- Figure: 37,294,677 x 1 x 150.83 = $5.6252bn; the lab's is $5.6252bn; ratio 1.000000.

**Verdict: agrees.** Nothing in doubt.

## All twenty

| id | key | as-of day | lab, $bn | hand, $bn | ratio | verdict | note |
|---|---|---|---|---|---|---|---|
| S21 | AMKR | 2021-10-29 | 5.3600 | 5.3600 | 1.000000 | agrees | The 10-Q was accepted at 16:53 New York time on the as-of day, 53 minutes after the close. The count before it gives a figure 0.07% lower. |
| S22 | TNDM | 2022-02-28 | 7.1939 | 7.1939 | 1.000000 | agrees | Nothing in doubt. |
| S23 | HLNE | 2026-10-30 | none | none | n/a | could not be checked | No market cap is what the ruling says, and that call was followed. The count known on the day (10-Q filed 2026-08-04) is not on disk. A count dated the as-of day but filed 2026-11-03 would give about $4.68bn. |
| S24 | THO | 2021-07-30 | 6.5531 | 6.5531 | 1.000000 | agrees | The same count is on the cover of three reports running; the averages bear it out. |
| S25 | TXNM | 2017-03-31 | 2.9472 | 2.9472 | 1.000000 | agrees | The company was PNM Resources on the day; same company number. |
| S26 | RGLD | 2019-04-30 | 5.7039 | 5.7039 | 1.000000 | agrees | Nothing in doubt. |
| S27 | NBIX | 2024-01-31 | 13.7327 | 13.7327 | 1.000000 | agrees | Nothing in doubt. |
| S28 | NYT | 2026-05-29 | 12.1870 | 12.1870 | 1.000000 | agrees | The average covers classes A and B, and is within 2% of the covers' sum on the three reports on disk. |
| S29 | COLM | 2026-06-30 | 3.1615 | 3.1615 | 1.000000 | agrees | Nothing in doubt; the count is falling. |
| S30 | HLI | 2025-08-29 | 13.1992 | 13.1992 | 1.000000 | agrees, with a doubt | The average leaves out unvested restricted shares. The covers' sum public on the day, 69,793,761, gives $13.91bn, 5.4% more. |
| S31 | CONE | 2018-09-28 | 6.2839 | 6.2839 | 1.000000 | agrees | The newest count filed by the day, but a share sale in the last days of September took the count to 105,834,067 by 2018-09-30, 6.8% more. |
| S32 | OVV | 2024-04-30 | 13.8315 | 13.8315 | 1.000000 | agrees | Nothing in doubt. |
| S33 | CGNX | 2018-10-31 | 7.3767 | 7.3767 | 1.000000 | agrees | The count is after the 2017 split. The balance-sheet tag holds a pre-split figure at 2017-12-31, not used here. |
| S34 | WSO | 2019-09-30 | 5.8257 | 5.8257 | 1.000000 | agrees, with a doubt | The average leaves out unvested restricted shares. On the 2015, 2021 and 2026 reports on disk the two classes add to 1.07 to 1.10 times the average, so all the shares together would probably give 7% to 10% more. |
| S35 | SEDG | 2021-05-28 | 13.4104 | 13.4104 | 1.000000 | agrees | Nothing in doubt. |
| S36 | ASB | 2025-08-29 | 4.4729 | 4.4729 | 1.000000 | agrees | Nothing in doubt. |
| S37 | LEA | 2020-09-30 | 6.5368 | 6.5368 | 1.000000 | agrees | Nothing in doubt. |
| S38 | SAIL | 2021-12-31 | 4.5084 | 4.5084 | 1.000000 | agrees | The price file stops on 2022-08-15, so it is the company taken private in 2022. |
| S39 | PRSP | 2018-08-31 | 3.8549 | 3.8549 | 1.000000 | agrees | The count beside it on the first 10-K, which is on disk, is 0.02% lower. |
| S40 | LSTR | 2022-03-31 | 5.6252 | 5.6252 | 1.000000 | agrees | Nothing in doubt. |
