# The returns: every event the lab's prices miss

Part A, written on 26 Dec 2026, from 7:16pm NZ (from the clock), on branch `lead/returns`. It measures. No price, list, rule or table is changed, no entry, gate or baseline was run, and no
call was made to Alpaca. The method was committed before any result: `research/workstreams/phase_2/returns_method.md`. Results are in `research/workstreams/phase_2/results/`, files `returns_*.json`; a
test holds the tables to them (`tests/research/test_report_02d.py`). 67 calls were made at SEC, all of them approved: 10, 3, 2 and 52.

## Bottom line

- **51 events are missing**: 26 confirmed in filings, 24 likely, and 1 that cannot be said. On such a day the lab hands over a fall, or a rise, that no shareholder had. Report 02c knew of 13. (Wyndham's is
  counted under its two keys.)
- **They are large and they are wide.** 45 of the 64 rows cross a member hold: 41, 121, 235 and 479 holds at 21, 63, 126 and 252 trading days, to May 2024. The large names are Yum, Citrix, Pentair, Wyndham, DuPont
  (DWDP), Pfizer, Merck, IBM, International Paper, Johnson Controls, Biogen, Realty Income, Zimmer and Becton Dickinson.
- **A kind nobody had looked for: stock dividends.** Commerce Bancshares pays 5% in shares every December and Tootsie Roll 3% every March. The lab carries none before 2020. From 2020 Alpaca lists Commerce's
  5% as $1.05 in cash, since it reads the multiplier 1.05 as dollars.
- **The opposite is there too, three times.** Healthcare Realty's $4.82 of 21 July 2022 is taken out twice. Something of $9.23 is taken out of Willis Towers Watson on 30 Dec 2021 that nobody paid.
  Chord's $15.00 of 1 July 2022 is taken out as $16.70.
- **One ruling left as a known limit is worth 11.7 points**: Trane (TT), 2 March 2020.
- **PG&E and Permian are settled.** PG&E's 477.7 million extra shares are its own. Permian's covers count both classes, so its 8 months stand.
- **What it would take**: 25 calls at SEC and 15 at Alpaca, after a dry run of each. Section 8 has what needs a ruling.
- **For the site**: a miss after 2020 can be in production's prices too. That was not looked at (item 20 of the Phase 4 list).

## 1. The known days

Each sentence is in `returns_said.csv`, held word for word to the saved filing by the script.

| Name | What one share was handed | The first day without it |
|---|---|---|
| YUM | One Yum China share | 1 Nov 2016 |
| CTXS | 0.171844291 of a LogMeIn share. The business was handed out and merged the same day | 1 Feb 2017 |
| ASH | 2.745338 Valvoline shares | 15 May 2017 |
| PNR | One nVent share | 1 May 2018 |
| DWDP | One Corteva share for three, and a one-for-three reverse split: DD's two rulings | 3 Jun 2019 |
| KAR | One IAA share | 28 Jun 2019 |
| SNX | One Concentrix share | 1 Dec 2020 |
| XPO | One GXO share | 2 Aug 2021 |
| ZD | One Consensus share for three | 8 Oct 2021 |
| ENOV | One ESAB share for three. The reverse split that day is carried already | 5 Apr 2022 |
| VYX | One NCR Atleos share for two | 17 Oct 2023 |

- **The lab carries none of the eleven.**
- **TNL and WYN stay likely.** The approved filing, of 31 May 2018, is about the purchase of La Quinta and calls the hotels' hand-out "previously announced". The one that should give the terms is the 8-K of 4 June 2018
  (0001104659-18-037818): one call.
- **Where both the terms and a close are on disk, a holder's day comes out ordinary**: Ashland +3.5% where the lab has -48.3%, Pentair +0.4% where it has -33.4%.

## 2. Every event, and what it touches

Size: what was handed out over the close the day before. "~" is the fall against the middle move of every key that day, and holds the day's own news. Holds: member holds that cross the day, at 21, 63, 126 and 252
trading days, both indexes, entered to May 2024. Looked back over: member months to May 2024 in which the day is inside the window of momentum (the score's and the control table's), and of WS06-RESMOM, the longest.
A hold can cross two events. The evidence for each is in `returns_events.csv`.

| Key | Day | What | Class | Size | Holds | Looked back over |
|---|---|---|---|---|---|---|
| YUM | 1 Nov 2016 | Yum China | confirmed | ~29.0% | 1, 2, 5, 10 | 11, 36 |
| CTXS | 1 Feb 2017 | GoTo, into LogMeIn | confirmed | 20.1% | 1, 3, 5, 11 | 11, 36 |
| ASH | 15 May 2017 | Valvoline | confirmed | 51.8% | 1, 3, 6, 12 | 11, 36 |
| PNR | 1 May 2018 | nVent | confirmed | 33.8% | 1, 3, 6, 12 | 12, 36 |
| DWDP | 3 Jun 2019 | Corteva and a reverse split | confirmed | 139.1% | 0, 2, 6, 12 | 0, 0 |
| KAR | 28 Jun 2019 | IAA | confirmed | 62.5% | 0, 0, 0, 0 | 9, 27 |
| SNX | 1 Dec 2020 | Concentrix | confirmed | 65.5% | 1, 3, 5, 12 | 12, 36 |
| XPO | 2 Aug 2021 | GXO | confirmed | 45.5% | 1, 3, 6, 12 | 12, 33 |
| ZD | 8 Oct 2021 | Consensus | confirmed | ~19.8% | 1, 3, 6, 12 | 11, 31 |
| ENOV | 5 Apr 2022 | ESAB | confirmed | 38.3% | 1, 3, 6, 12 | 11, 25 |
| VYX | 17 Oct 2023 | NCR Atleos | confirmed | ~40.7% | 1, 3, 6, 12 | 2, 3 |
| HOT | 13 May 2016 | Vistana, into ILG | likely | ~7.6% | 1, 3, 5, 5 | 3, 4 |
| JCI | 31 Oct 2016 | Adient | likely | 10.4% | 1, 2, 5, 10 | 11, 37 |
| BIIB | 2 Feb 2017 | Bioverativ | likely | 8.0% | 2, 4, 6, 12 | 11, 36 |
| WYN | 1 Jun 2018 | Wyndham Hotels | likely | 56.6% | 0, 2, 6, 12 | 0, 0 |
| TNL | 1 Jun 2018 | The same, under the later key | likely | 56.6% | 0, 0, 0, 0 | 11, 36 |
| KLXI | 17 Sep 2018 | KLX Energy | likely | ~14.7% | 1, 3, 6, 12 | 0, 0 |
| SPWR | 27 Aug 2020 | Maxeon | likely | ~19.4% | 0, 0, 0, 0 | 0, 20 |
| PFE | 17 Nov 2020 | Upjohn, into Viatris | likely | 5.4% | 1, 3, 6, 12 | 11, 36 |
| MRK | 3 Jun 2021 | Organon | likely | 4.9% | 1, 3, 7, 12 | 11, 35 |
| IP | 1 Oct 2021 | Sylvamo | likely | ~6.1% | 1, 2, 5, 12 | 11, 31 |
| IBM | 4 Nov 2021 | Kyndryl | likely | 4.2% | 1, 3, 6, 12 | 11, 30 |
| O | 15 Nov 2021 | Orion Office | likely | ~2.3% | 1, 3, 6, 12 | 11, 30 |
| ZBH | 1 Mar 2022 | ZimVie | likely | ~0.8% | 1, 3, 6, 11 | 12, 26 |
| BDX | 1 Apr 2022 | Embecta | likely | ~2.0% | 0, 3, 6, 11 | 11, 25 |
| FNF | 1 Dec 2022 | F&G | likely | ~4.5% | 0, 0, 0, 0 | 3, 8 |
| FBIN | 15 Dec 2022 | MasterBrand | likely | ~4.7% | 1, 3, 6, 12 | 11, 17 |
| JEF | 17 Jan 2023 | Vitesse Energy | likely | ~5.1% | 1, 3, 6, 12 | 11, 16 |
| GME | 3 Oct 2025 | Warrants | likely | ~7.2% | 0, 0, 0, 0 | 0, 0 |
| OXY | 3 Aug 2020 | Warrants | cannot be said | ~3.8% | 0, 2, 6, 11 | 11, 36 |
| CHTR | 18 May 2016 | One old share for 0.9042 new | confirmed | 10.7% | 0, 0, 0, 0 | 8, 32 |
| CBSH | 30 Nov 2016 | 5% in shares | confirmed | 4.8% | 1, 3, 5, 11 | 11, 37 |
| CBSH | 29 Nov 2017 | 5% in shares | confirmed | 4.9% | 1, 3, 6, 12 | 11, 37 |
| CBSH | 29 Nov 2018 | 5% in shares | confirmed | 4.7% | 1, 3, 6, 12 | 11, 37 |
| CBSH | 2 Dec 2019 | 5% in shares | confirmed | 4.8% | 1, 3, 5, 12 | 11, 36 |
| TR | 4 Mar 2016 | 3% in shares | confirmed | 3.0% | 1, 3, 3, 3 | 11, 36 |
| TR | 3 Mar 2017 | 3% in shares | confirmed | 2.9% | 2, 4, 7, 12 | 11, 36 |
| TR | 5 Mar 2018 | 3% in shares | confirmed | 2.9% | 2, 4, 7, 12 | 11, 36 |
| TR | 4 Mar 2019 | 3% in shares | confirmed | 3.0% | 2, 4, 7, 13 | 11, 33 |
| MDC | 2 Dec 2016 | 5% in shares | confirmed | 4.8% | 0, 0, 0, 5 | 0, 0 |
| LEN | 9 Nov 2017 | One class B share for 50 | likely | under 2.0% | 1, 3, 6, 12 | 11, 36 |
| AIV | 21 Feb 2019 | $1.93 in cash and shares | confirmed | 3.9% | 1, 3, 6, 12 | 11, 22 |
| PK | 17 Jan 2017 | $2.79 in cash and shares | likely | 9.6% | 0, 0, 0, 0 | 0, 4 |
| BRBR | 11 Mar 2022 | One new share and $2.97 | confirmed | 10.9% | 0, 0, 0, 0 | 11, 26 |
| CBSH | 1 Dec 2020 | 5% in shares, carried as $1.05 | confirmed | 3.2% | 1, 3, 5, 12 | 12, 36 |
| CBSH | 1 Dec 2021 | The same | confirmed | 3.3% | 1, 3, 5, 12 | 12, 29 |
| CBSH | 1 Dec 2022 | The same | confirmed | 3.4% | 1, 3, 5, 12 | 11, 17 |
| CBSH | 1 Dec 2023 | The same | confirmed | 2.8% | 1, 3, 5, 12 | 4, 5 |
| CBSH | 3 Dec 2024 | The same | confirmed | 3.3% | 0, 0, 0, 6 | 0, 0 |
| CBSH | 2 Dec 2025 | The same | confirmed | 2.8% | 0, 0, 0, 0 | 0, 0 |
| HR | 21 Jul 2022 | $4.82 taken out twice | confirmed | 25.0% | 0, 0, 0, 0 | 11, 22 |
| CHRD | 1 Jul 2022 | $15.00 taken out as $16.70 | likely | 2.0% | 0, 0, 0, 0 | 4, 14 |
| WTW | 30 Dec 2021 | $9.23 nobody paid | likely | 4.0% | 1, 3, 6, 12 | 11, 29 |
| TT | 2 Mar 2020 | Left as it is by a ruling | confirmed | 11.7% | 1, 3, 6, 12 | 12, 36 |

- **In the last ten rows and DWDP's the size is the gap between the lab's day and a holder's.** Those ten are carried, at a wrong amount.
- **GME and CBSH of 2025 cross holds only from June 2024 on**, inside the lockbox. Holds were counted there. No return was read.
- **Ten touch nothing** and can be known limits: ALV, ENSG, LGND, XRX, TR (2026), MDC (2017, 2019 and 2021), and the other keys HLS and OAS.
- **The other features.** An event inside momentum's year is inside the year of WS06-HIGH52, WS06-LOWVOL and WS06-STEADY, the 200 days of WS06-GOLDEN and the shorter windows too; counts for all fourteen are in the result file.
  WS-02's entries read no price.
- **"Confirmed" is for the event.** For the stock dividends it rests on the companies' own filed figures, restated by exactly that ratio, and not on a sentence, but for Tootsie Roll's of 2026. The days of M.D.C.'s are from the price.
- **From general knowledge, and still to be read**: the rates of BIIB, MRK, IBM and WYN, Park's $2.79, that Lennar's was class B, and Aimco's first day.

## 3. The wider search

**How many each way would find**, on events the lab already has right:

| | Of 63 |
|---|---|
| Known events, one for each company and day | 63 |
| A, the spin-off tag | 35 |
| B, item 2.01 within the days | 54 |
| B with a fall of 10% or more | 50 |
| C, Form 10-12B | 50 |
| None of the three | 4 |
| Alpaca's typed list | 26 |

- **The four seen by none** are Black Knight (FNF, 2017), Wabtec (GE, 2019), BellRing (POST, 2022) and Waters (BDX, 2026): businesses merged away, or shares of a company that already traded. So about one hand-out in sixteen could
  still be missed. **That is a hopeful figure**: these 63 were found from the price files, so they are the large ones.
- **What each way finds that the others miss.** A: Starwood (HOT) stands out by its tag alone, its fall being under 10%. B: Ligand, and the size of the fall. C: Fidelity National (FNF) and Jefferies. Alpaca's typed list, a fourth source: the warrants of
  GameStop and Xerox.
- **No way sees a stock dividend, an exchange of shares, or a dividend part in shares.** 18 of the 51 are of those kinds or rest on general knowledge. They were found by reading, by a search of restated share counts added after the method
  was committed (`returns_small_splits.py`, whose first rule missed two known names and was widened, both kept), and by the tag for dividends in shares.
- **Way C**: 52 indexes, 14,083,751 filings, 322 companies with a Form 10-12B. 101 were tied to a lab name, 7 of those with bars by general knowledge alone; 221 have no parent among the lab's names.
- **What is not read.** Way B looked at 1,957 reports of completed deals. 969 have a fall of 1% to 10% and nothing else to say what they were: nearly all are purchases and sales. Reading them all is 969 calls. Part of the filing list is
  still missing for 33 keys.
- **What this cannot see**: a hand-out under about 2% with no tag, no Form 10-12B and no typed row; warrants before 2025, such as Occidental's, found only because it was remembered.

## 4. Other keys of one company

17 companies have two or more keys. Of 310 rulings that change a price, 8 fall on one of them.

| Keys | Day | What | Member holds |
|---|---|---|---|
| DWDP lacks DD's | 3 Jun 2019 | Corteva and the reverse split | 20 |
| HLS lacks EHC's | 1 Jul 2022 | Alpaca's own amount, 1.0 points from the engine's | None |
| OAS lacks CHRD's dividends | 18 Mar, 31 May, 1 Jul 2022 | $3.00, $2.94 and $15.00, listed under CHRD | None |

HLS was last a member in December 2017 and OAS in November 2019, so both are known limits. No other pair differs by 0.5% on any day.

## 5. The opposite

3,256,217 key days were read. On 411 something over 1% is left once splits and listed dividends are out.

- 60 are ruled events, each taken out once. 230 are cash dividends in the company's own filings, listed under no ticker the lab asks for. 16 are spin-offs carried at Alpaca's own amount, 3 are left by a ruling.
- **102 had nothing to explain them, and were read one by one.** 97 are ordinary: ruled dividends of another company, cash dividends not yet filed or tagged, special dividends. Two are spin-offs under a
  company's other key (HLS, and DWDP in November 2025). Three are wrong: HR, WTW and CHRD.
- **No spin-off or split is taken out twice.** S&P Global on 1 July 2026 is the one hand-out whose close did not fall; it has a Form 10-12B, a tag and a report, so it happened.

**A large cash dividend distorts the day, though it is taken out once.** Alpaca's way puts the whole day's move on the small price left after the dividend. This was not asked for and showed on the same days:

| Key | Day | Dividend | The lab's day is over a holder's by |
|---|---|---|---|
| VC | 25 Jan 2016 | $43.41 | +1.7 points |
| MLI | 10 Mar 2017 | $8.00 | +1.5 points |
| DPS | 10 Jul 2018 | $103.75 | +9.6 points |
| KDP | 10 Jul 2018 | The same, a later key | +9.6 points |
| GEN | 3 Feb 2020 | $12.00 | +1.9 points |
| AIV | 3 Nov 2020 | $8.20 | +3.2 points |
| HR | 21 Jul 2022 | Taken out twice, as above | +8.4 points |

## 6. The 43 days

**18 are events and 25 are real moves** (`returns_43_days.csv`, one line each).

- **IFF, 1 Feb 2021: a real move.** Its holders were handed nothing: no list, no tag and no Form 10-12B has anything. DuPont's nutrition business was merged in that day. What drove the 15.8% is not read: its report is not on disk.
- **New among them**: Charter, whose holders got 0.9042 of a new share for each old one, so 10.7 points of an 11.8% rise were no gain; and Healthcare Realty.
- **For most of the 25 the cause is general knowledge.** What the files show is that nothing was handed out.

## 7. PG&E and Permian, for the seventh build

- **PG&E (ruling J): settled.** Both covers say it. October 2022: "Includes 342,743,590 shares of common stock held by PG&E ShareCo LLC, a wholly-owned subsidiary of PG&E Corporation, and 135,000,000 shares of common stock held by Pacific Gas and
  Electric Company." July 2023: 67,743,590 and 410,000,000. Each adds up to 477,743,590: the company's own shares.
- **The 506 million of July 2023 is that and 28.5 million more**, which came on the market between 30 June and 19 July. The cover less its own shares is 2,091,241,338, and the balance sheet 2,062,781,659 is 1.4% under it. Ruling J takes the balance sheet: a known limit.
- The two reports speak for 7 of the 50 months. In the other 43 the gap is the same 477,743,590 to the share, from the figures.
- **Permian (ruling P): the cover stands in all 8 months.** Each of the three reports counts both classes: 321,327,851 class A and 244,627,559 class C in July 2023; 582,405,333 and 187,544,561 in April 2024; 701,856,780 and 100,680,108 in July 2024.
- **Permian's 9 blank months (ruling J)**: the count in use for February to April 2024 is class A alone, as thought. The report of May 2024 gives 540,789,758 class A and 230,962,833 class C for 31 Dec 2023, 771,752,591 in all.

## 8. What needs a ruling

1. **The confirmed hand-outs** (Section 1, and BRBR and CHTR): put in, with the engine's factor as ruled on 8 Dec? YUM, ZD and VYX need a first close.
2. **The likely ones**: 25 filings at SEC, one for each event, to confirm the terms and the day. Then 15 first closes at Alpaca: CCSI, EMBC, FG, GME.WS, KLXE, LEN.B, MAXN, MBC, NATL, ONL, OXY.WS, SLVM, VTS, YUMC and ZIMV. Each
   after its own dry run; a second answer is asked for where a close fails the pull's check. Leave any out?
3. **Stock dividends**: treat each as a split (1.05, 1.03, 1.08) in the prices and the share counts, and take out Alpaca's $1.05 and $1.08? Tootsie Roll's $1.03 of 2020 to 2025 is within 1% of right.
4. **HR, WTW and CHRD**: carry the listed dividend once, and nothing else?
5. **TT**: its ruling of 8 Dec left it since no filing gives the whole rate. At 0.8824 a share the lab's day is 11.7 points too low. One of the 25 filings is for it.
6. **Large cash dividends** (Section 5): put right DPS, GEN, AIV, MLI and VC, or a known limit?
7. **The 16 spin-offs carried at Alpaca's own amount**, 3 of them before June 2024 (Kellogg, MDU and W. P. Carey). The rule of 8 Dec would give them the engine's factor once terms and a close are cited. MDU's, by the typed rate, is 0.9 points off. A known limit?
8. **The 969 unread reports**: a known limit?

# Part B, first half: the prices put right

> **Corrected on 27 Dec 2026** (ruling HH, after the review `02d-returns-review.md`). The words below stay as they were written.
> - **B.2, "The other 11 are cash"**: not so for three of them. Aimco's two dividends were mostly paid in shares: 4.5 million shares beside $67.1 million in cash in 2019, and $7.38 of the $8.20 in 2020.
>   Mueller's $8.00 was, from general knowledge and not read in a filing, $3.00 in cash and $5.00 of debentures at face value. Its day stands.
> - **B.2, Visteon's dividend**: Section 5 has $43.41 and B.2 has $43.40. The vendor's list has $43.40, and that is what is carried.
> - **B.4, "What they cannot see"**: more than it says. The four checks hold the lab to its own tables, so a wrong day, ratio or close written into those tables passed all of them: 6 of the 14 faults the review
>   planted. A standing second reading now sees each of the six (C.2).
> - **Noted** (the review's fault 4): "before" was saved 9 seconds before the commit of its script. The review made it again from that commit's tree, and it is the same in every row.
> - Two rows of B.3, Pfizer's and Starwood's, are settled since, and Aimco's of 2019 changed in momentum and the share count (Part C).

Written on 26 Dec 2026, from 8:33pm NZ (from the clock), by rulings Q to BB (`research/HANDOFF.md`, word for word). Part A above stays as it was written; its own results are the files `returns_*_run1.json`. No entry, gate, baseline or
bound was run and no table was made. `tests/research/test_report_02d_b.py` holds the tables below to the result files.

## B.1 Bottom line

- **54 days of 41 keys are put right, and nothing else moved.** Over all 3,256,220 key days of 1,416 keys, 54 changed: exactly the 54 that a ruling names (`returns_b_every_key.json`).
- **Each now gives what a holder had.** The largest gap left is Chord's, 0.3 points, since ruling S takes its dividend out once and nothing else.
- **Six events stay out and are named** (B.3). Three of them are real money on days that cross holds: Pfizer (5.4%), Starwood (about 7.6%) and Realty Income (about 2.3%). One report each may settle Pfizer and Starwood; Realty Income needs a word on a ticker list.
- **Of the member holds of 252 trading days entered to May 2024, 233 changed in the S&P 500 and 241 in the S&P 400**, by 5.6% and 5.0% in the middle case (B.5).
- **Calls**: 30 at SEC (27, then 3) and 26 at Alpaca, each after its dry run.

## B.2 Every day put right

The closes are as traded, the day before and the day. "Handed out" is what one share, as it was after the day, came with. The last column is worked out from the terms and the closes alone, and not by the lab's code.

| Key | Day | Ruling | Closes | What one old share became or came with | The lab's day before | The lab's day now | A holder's day |
|---|---|---|---|---|---|---|---|
| YUM | 1 Nov 2016 | Q | 86.28, 60.69 | 1 YUMC at 26.19 | -29.7% | +0.7% | +0.7% |
| CTXS | 1 Feb 2017 | Q | 91.19, 71.24 | 0.171844291 LOGM at 106.60 | -21.9% | -1.8% | -1.8% |
| ASH | 15 May 2017 | Q | 121.75, 62.93 | 2.745338 VVV at 22.96 | -48.3% | +3.5% | +3.5% |
| PNR | 1 May 2018 | Q | 67.28, 44.82 | 1 NVT at 22.72 | -33.4% | +0.4% | +0.4% |
| DWDP | 3 Jun 2019 | Q | 30.52, 76.10 | 1 CTVA at 24.81, 1/3 share | +149.3% | +10.2% | +10.2% |
| KAR | 28 Jun 2019 | Q | 62.08, 25.00 | 1 IAA at 38.78 | -59.7% | +2.7% | +2.7% |
| SNX | 1 Dec 2020 | Q | 160.31, 76.02 | 1 CNXC at 105.00 | -52.6% | +12.9% | +12.9% |
| XPO | 2 Aug 2021 | Q | 138.69, 83.95 | 1 GXO at 63.07 | -39.5% | +6.0% | +6.0% |
| ZD | 8 Oct 2021 | Q | 142.84, 114.10 | 1/3 CCSI at 64.88 | -20.1% | -5.0% | -5.0% |
| ENOV | 5 Apr 2022 | Q | 39.06, 70.45 | 1 ESAB at 44.88, 1/3 share | -39.9% | -1.6% | -1.6% |
| VYX | 17 Oct 2023 | Q | 27.08, 16.18 | 1/2 NATL at 21.34 | -40.3% | -0.8% | -0.8% |
| WYN | 1 Jun 2018 | R | 108.44, 48.71 | 1 WH at 61.40 | -55.1% | +1.5% | +1.5% |
| TNL | 1 Jun 2018 | R | 108.44, 48.71 | 1 WH at 61.40 | -55.1% | +1.5% | +1.5% |
| JCI | 31 Oct 2016 | R | 43.76, 40.32 | 1/10 ADNT at 45.51 | -7.9% | +2.5% | +2.5% |
| BIIB | 2 Feb 2017 | R | 281.69, 264.23 | 1/2 BIVV at 44.98 | -6.2% | +1.8% | +1.8% |
| KLXI | 17 Sep 2018 | R | 73.60, 62.42 | 0.4 KLXE at 29.99 | -15.2% | +1.1% | +1.1% |
| SPWR | 27 Aug 2020 | R | 13.62, 11.04 | 1/8 MAXN at 19.00 | -18.9% | -1.5% | -1.5% |
| MRK | 3 Jun 2021 | R | 75.87, 73.91 | 1/10 OGN at 37.00 | -2.6% | +2.3% | +2.3% |
| IP | 1 Oct 2021 | R | 55.92, 53.26 | 1/11 SLVM at 33.00 | -4.8% | +0.6% | +0.6% |
| IBM | 4 Nov 2021 | R | 127.13, 120.85 | 1/5 KD at 26.38 | -4.9% | -0.8% | -0.8% |
| ZBH | 1 Mar 2022 | R | 127.19, 124.14 | 1/10 ZIMV at 25.53 | -2.4% | -0.4% | -0.4% |
| BDX | 1 Apr 2022 | R | 266.00, 262.50 | 1/5 EMBC at 30.50 | -1.3% | +1.0% | +1.0% |
| FNF | 1 Dec 2022 | R | 40.36, 38.54 | 68/1000 FG at 19.13 | -4.5% | -1.3% | -1.3% |
| FBIN | 15 Dec 2022 | R | 61.90, 57.62 | 1 MBC at 7.70 | -6.9% | +5.5% | +5.5% |
| JEF | 17 Jan 2023 | R | 40.47, 38.32 | 1/8.49668 VTS at 14.40 | -5.3% | -1.1% | -1.1% |
| LEN | 9 Nov 2017 | R | 58.56, 58.93 | 1/50 LEN.B at 49.88 | +0.6% | +2.3% | +2.3% |
| TT | 2 Mar 2020 | T | 129.04, 100.55 | 0.8824 IR at 32.80 | -11.4% | +0.4% | +0.4% |
| CBSH | 30 Nov 2016 | Q | 57.50, 54.81 | 1.05 share, $0.225 | -4.3% | +0.5% | +0.5% |
| CBSH | 29 Nov 2017 | Q | 58.33, 57.13 | 1.05 share, $0.225 | -1.7% | +3.2% | +3.2% |
| CBSH | 29 Nov 2018 | Q | 66.28, 62.09 | 1.05 share, $0.235 | -6.0% | -1.3% | -1.3% |
| CBSH | 2 Dec 2019 | Q | 67.03, 63.55 | 1.05 share, $0.26 | -4.8% | -0.1% | -0.1% |
| CBSH | 1 Dec 2020 | Q | 65.96, 63.12 | 1.05 share, $0.27 | -2.3% | +0.9% | +0.9% |
| CBSH | 1 Dec 2021 | Q | 69.80, 65.25 | 1.05 share, $0.2625 | -4.7% | -1.5% | -1.5% |
| CBSH | 1 Dec 2022 | Q | 74.92, 70.80 | 1.05 share, $0.265 | -3.8% | -0.4% | -0.4% |
| CBSH | 1 Dec 2023 | Q | 50.57, 49.53 | 1.05 share, $0.27 | +0.5% | +3.4% | +3.4% |
| CBSH | 3 Dec 2024 | Q | 73.15, 68.75 | 1.05 share, $0.27 | -4.3% | -1.0% | -0.9% |
| CBSH | 2 Dec 2025 | Q | 54.50, 50.59 | 1.05 share, $0.275 | -4.9% | -2.0% | -2.0% |
| TR | 4 Mar 2016 | Q | 34.00, 33.45 | 1.03 share, $0.09 | -1.4% | +1.6% | +1.6% |
| TR | 3 Mar 2017 | Q | 39.65, 38.05 | 1.03 share, $0.09 | -3.8% | -0.9% | -0.9% |
| TR | 5 Mar 2018 | Q | 33.85, 32.15 | 1.03 share, $0.09 | -4.8% | -1.9% | -1.9% |
| TR | 4 Mar 2019 | Q | 37.09, 36.45 | 1.03 share, $0.09 | -1.5% | +1.5% | +1.5% |
| MDC | 2 Dec 2016 | Q | 26.59, 25.45 | 1.05 share | -4.3% | +0.5% | +0.5% |
| CHTR | 18 May 2016 | AA | 203.36, 227.41 | 0.9042 share | +11.8% | +1.1% | +1.1% |
| WTW | 30 Dec 2021 | S | 238.43, 237.12 | $0.80 | +3.8% | -0.2% | -0.2% |
| CHRD | 1 Jul 2022 | S | 121.65, 109.30 | $15 | +4.1% | +2.5% | +2.2% |
| HR | 21 Jul 2022 | S | 29.19, 24.51 | $4.82 | +25.4% | +0.6% | +0.5% |
| VC | 25 Jan 2016 | U | 103.15, 62.12 | $43.40 | +4.0% | +2.3% | +2.3% |
| MLI | 10 Mar 2017 | U | 38.93, 33.18 | $8 | +7.3% | +5.8% | +5.8% |
| DPS | 10 Jul 2018 | U | 123.66, 22.19 | $103.75 | +11.5% | +1.8% | +1.8% |
| KDP | 10 Jul 2018 | U | 123.66, 22.19 | $103.75 | +11.5% | +1.8% | +1.8% |
| GEN | 3 Feb 2020 | U | 28.42, 17.15 | $12 | +4.4% | +2.6% | +2.6% |
| AIV | 3 Nov 2020 | U and BB | 32.12, 26.96 | $8.20 | +12.7% | +9.5% | +9.5% |
| AIV | 21 Feb 2019 | AA and BB | 49.15, 49.58 | 1/1.03119 share, $2.02/1.03119 | -2.2% | +1.8% | +1.8% |
| BRBR | 11 Mar 2022 | AA | 27.34, 24.52 | $2.97 | -10.3% | +0.5% | +0.5% |

- **The days changed in 43 of the 54 for momentum too**, which reads closes with no dividend in them. The other 11 are cash: the closes momentum reads still show those falls (DPS and KDP -82%, VC and GEN -40%). That is how the lab, and the site's own score, read
  momentum: a known limit, not touched.
- **Share counts** change on 17 days: the 15 stock dividends, Charter's exchange (0.9042), and DWDP's reverse split. Enovis's was carried already.
- **HR does not reach ruling U**: with its dividend taken out once, its day is 0.1 points over a holder's.
- **Trane's whole rate was on disk already**, in its own report on the first quarter of 2020, written ".8824" without the nought. That may be why it was missed on 8 Dec; how that search was made was not looked up.
- **Aimco (ruling BB)**: a reverse split came with each dividend, 1 for 1.03119 on 21 Feb 2019 and 1 for 1.23821 on 1 Dec 2020, and the lab carries both. The 2.02 a share is the final amount in its report on the first quarter of 2019. It is on the shares
  after the reverse split: $67.5 million in cash and 4.49 million shares at about $50 make 2.02 on those, not on the older ones.
- **Commerce's quarterly dividend falls on the same day as its shares.** From 2020 only the 1.05 comes out; the 27 cents stay in.
- **Aimco's day of 2020 had an older ruling** (its dividend is listed twice). The new one takes its place, in the code; the older table is not touched.

## B.3 What stays out, by name

| Key | Day | Size | Holds | Why |
|---|---|---|---|---|
| HOT | 13 May 2016 | ~7.6% | 1, 3, 5, 5 | Its report says it was completed on 11 May, and the close fell on the 13th, not the 12th. The terms are whole: 0.4309 of an ILG share |
| PFE | 17 Nov 2020 | 5.4% | 1, 3, 6, 12 | Its report says 16 Nov; only Alpaca says the 17th, and the close fell on both. The terms are whole: 0.124079 of a Viatris share |
| O | 15 Nov 2021 | ~2.3% | 1, 3, 6, 12 | Terms and day are cited. Orion's close (21.30) fails the pull's check: one of the three copies of SEC's ticker list around the day still gives ONL to Oxford Northeast, and the check wants none |
| OXY | 3 Aug 2020 | ~3.8% | 0, 2, 6, 11 | No filing read gives a rate a share, or the first day without the warrants |
| GME | 3 Oct 2025 | ~7.2% | None to May 2024 | The warrants did not trade until 8 Oct, so there is no close on the day |
| PK | 17 Jan 2017 | 9.6% | None | Its report of 4 Jan 2017 has no such dividend in it, and no call was left |

- **What would settle them**: Pfizer's report of 16 Nov 2020 (0001193125-20-294847) and Starwood's of 12 May 2016 (0001104659-16-120268), one call each; Occidental's of 27 Jul 2020 (0001140361-20-016673) and Park's annual report for 2016, one each. For Realty Income, a word that a
  copy of the list which is out of date does not count, or a second answer from Alpaca (one call).
- **Ruling V**: MDU's day is 0.9 points over a holder's, under the line, so it stays. **Kellogg and W. P. Carey cannot be measured on the files on disk**: no close of WK Kellogg or of Net Lease Office is there. For their days to be a point off, those closes would have to be
  $2.38 from $15.87 and $8.14 from $17.12. They stay, as a known limit. The 13 from June 2024 on are on the Phase 3 list by name.
- **New: FBHS**, Fortune Brands' key until 14 Dec 2022, lacks the MasterBrand row its later key has. It was last a member in June 2016 and nothing of its reads across the day: a known limit, as HLS and OAS are.

## B.4 The checks

- **The first closes**: 28 of 29 pass the pull's own check, the 14 on disk among them. Realty Income's fails, was read, and is out.
- **The four checks were run again** from the commit of the fixes. `returns_events`: all 54 ruled days are right, none missing. `returns_opposite`: no event is taken out twice, and no day is left with nothing to explain it that was not there before. `returns_same_company`: DWDP is
  gone from the list; FBHS is new to it.
- **Three planted faults, each in a copy of the tables** (`returns_b_plants.json`). With nothing planted, all three keys pass all the checks.

| Planted | Key | The lab's day would be | Seen by |
|---|---|---|---|
| A hand-out missed | YUM | -29.7% | `returns_events`, the comparison of every key |
| An event taken out twice | PNR | +51.3% | Both, and `returns_opposite` |
| A stock dividend read as cash | CBSH, 2016 | -2.5% | `returns_events`, the comparison of every key |

- **What they cannot see**: `returns_opposite` alone misses the first and the third. An event nobody has listed is still seen by none of these: report 02d's Section 3 says how many of those there may be.

## B.5 How many member holds changed, and by how much

A hold's size is how much more, or less, it is worth at its end than the lab said, read from the closes. No return of a hold was worked out, and none is joined to a signal. Entries to May 2024.

| Index | Trading days | Holds changed | Worth more, less | The middle change | The largest | Over 5% | Over 25% |
|---|---|---|---|---|---|---|---|
| S&P 500 | 21 | 18 | 14, 4 | 7.1% | 51% | 11 | 3 |
| S&P 500 | 63 | 56 | 42, 14 | 5.6% | 126% | 32 | 12 |
| S&P 500 | 126 | 116 | 87, 29 | 5.6% | 126% | 69 | 28 |
| S&P 500 | 252 | 233 | 173, 60 | 5.6% | 126% | 139 | 57 |
| S&P 400 | 21 | 23 | 23, 0 | 4.4% | 138% | 10 | 5 |
| S&P 400 | 63 | 63 | 63, 0 | 5.0% | 138% | 30 | 15 |
| S&P 400 | 126 | 113 | 113, 0 | 5.0% | 138% | 57 | 29 |
| S&P 400 | 252 | 241 | 241, 0 | 5.0% | 138% | 125 | 60 |

- They are 19 names in the S&P 500 and 11 in the S&P 400, of about 51,000 and 40,000 member holds. **The errors nearly all ran one way: the lab said the holder lost what was handed to him in shares.**
- Entered from June 2024 on, inside the lockbox: 4, 6, 12 and 18 holds of the S&P 400, all Commerce's. They are counted and given no size.
- Momentum changes in 143 member months of the S&P 500 and 231 of the S&P 400. The control table still holds the old figures until the second half makes it again.

# Part C: the review settled, and the last six calls

Written on 27 Dec 2026, from 12:20pm NZ (from the clock), by rulings EE to HH and CC (`research/HANDOFF.md`, word for word). Parts A and B stay as they were written, but for the dated note at the top of Part B. Part B's own runs of three of the
checks are now the files `returns_*_run2.json`. No entry, gate, baseline or bound was run and no table was made. `tests/research/test_report_02d_c.py` holds the tables below to the result files.

## C.1 Bottom line

- **57 days of 44 keys are now right, and a second reading holds each of them.** It was made apart from the first, and a test runs it before every commit. It sees all six faults the review planted and no check saw.
- **Three of the six events left out are in**: Starwood, Pfizer and Realty Income. **Three stay out**: Occidental, GameStop and Park.
- **Aimco's day of 2019** no longer shows its reverse split in momentum or in the share count. Its return is the same.
- **Over all 3,256,220 key days, exactly the four days these rulings name changed**, each only in the figures its ruling changes.
- **One thing to know about Pfizer** (C.4): one of its reports gives an hour that points to the day before. No member hold and no month of momentum would differ.
- **DuPont's share count follows its exchange offer** (C.6). There is nothing to rule on.
- **Calls**: 3 at SEC and 3 at Alpaca, each made once after its dry run. None is left.

## C.2 The second reading (ruling EE)

`returns_second_reading.py` holds the lab to `own_terms.csv` and the closes of the review, and for a later event to `returns_second_terms.csv` and `returns_second_closes.json`. It looks in two places:

- **The tables**: every ruled term, day and close, and what the lab's tables do on that day to momentum's closes and to the share count. This part is a test, so it runs before every commit.
- **The lab's own days**: the return, momentum and the share count read off the price files, each held to what that kind of event should do. This part needs the data, so it is a script. A test refuses its result once any of the tables it read has changed.

All 57 days hold in both. Before ruling FF was carried out it named one day by itself: Aimco's, 21 Feb 2019. The six faults that passed every check were planted again, in copies only:

| Planted | Key | Seen in the tables | Seen in the lab's days | The honest control beside it |
|---|---|---|---|---|
| A wrong ratio, far off | ZD | Yes | Yes | Passes |
| A wrong ratio, near: one for eleven | JCI | Yes | Yes | Passes |
| A wrong company's close: the key's own | KAR | Yes | Yes | Passes |
| A close 4 dollars too low | BDX | Yes | Yes | Passes |
| A stock dividend put in the returns alone | CBSH | Yes | Yes | Passes |
| A wrong day, made the same way everywhere | PNR | Yes | Yes | Passes |

- **The three events added** were read from the filings by a separate reader, who was not shown the first reading. Both agree on every term, day and close. That reader said it remembered Pfizer's day in a general way, so for that one it was not fully blind.
- **What it still cannot see**: an event nobody has listed, and a mistake that both readings make.

## C.3 Aimco, 21 Feb 2019 (ruling FF)

| Figure | Before | After | Member months changed |
|---|---|---|---|
| The day's return | +1.81% | +1.81% | None |
| Momentum's day | -2.18% | +0.88% | 11 |
| What the day does to the share count | x 0.9697 | x 1.0000 | 3 |

- All are in the S&P 500. Momentum is about 3 points higher in 11 months, as of March 2019 to January 2020. The share count and the market cap are 3.1% higher in 3 months, as of February to April 2019: 148,766,616 shares and not 144,256,115. The review had
  estimated 2 months; the lab's own code gives 3. The universe table still holds the old count until the seventh build.
- The cash part still shows in momentum, as every cash dividend does.
- **November 2020 is a known limit.** On 3 Nov 2020 momentum reads -16.1%, where the day with the $7.38 paid in shares put in is +6.9%. The other $0.82 was cash. No member month's momentum reads across that day. One member month is as of a later day, 30 Nov 2020.

## C.4 The three that went in

| Key | Day | Closes | What one share came with | The lab's day before | The lab's day now | A holder's day |
|---|---|---|---|---|---|---|
| HOT | 13 May 2016 | 80.89, 74.12 | 0.4309 ILG at 14.47 | -8.4% | -0.7% | -0.7% |
| PFE | 17 Nov 2020 | 37.33, 36.04 | 0.124079 VTRS at 16.34 | -3.4% | +2.0% | +2.0% |
| O | 15 Nov 2021 | 72.74, 71.14 | 1/10 ONL at 21.30 | -2.2% | +0.7% | +0.7% |

- **Starwood**: the press release of 12 May 2016 says that "until the close of business today" a share still trades the regular way with the right to the ILG shares. So 13 May is the first day without it, by the filing's own word.
- **Pfizer**, by ruling GG: its report 0001193125-20-294847 says the deal was completed on 16 Nov 2020, with no hour, and that Viatris "will begin trading tomorrow, November 17, 2020". The next trading day is Alpaca's day, and the close fell on it.
  **Against it**: its other report of the same deal (0001193125-20-298356) does give an hour, 12:01 a.m. on 16 Nov, which alone would make the 16th the first day. The close fell on both days, 3.3% and then 3.5%.
  No member hold starts or ends between the two days and no window of momentum has its edge there, so the choice moves no result.
- **Realty Income**, by rulings CC and GG: Alpaca's second answer is one series with the first. The one copy of SEC's list in the 45 days after the day, of 1 Dec 2021, gives ONL to Orion. It was handed out on Friday 12 Nov 2021 with no hour given.
  The next trading day is Alpaca's day, and the close fell on it. No filing on disk says in words when a share trades without the right.

## C.5 What stays as it was

**Kellogg and W. P. Carey** could be measured at last. Both closes pass the pull's check. Both days are under ruling V's 1 point, so both stay at Alpaca's own amount:

| Key | Day | The new company's close | The lab's day | A holder's day | The gap |
|---|---|---|---|---|---|
| K | 2 Oct 2023 | 13.35 | -5.48% | -6.17% | 0.69 points |
| WPC | 2 Nov 2023 | 10.47 | +4.30% | +3.39% | 0.91 points |

Their rates (0.25 and 1/15) are those of Alpaca's typed list. No filing was read for them.

**Out, by name, with no further calls:**

- **Occidental** (3 Aug 2020, about 3.8%). Its terms are whole now: 0.125 of a warrant a share. No filing gives the first day without the warrants. They were handed out on 3 Aug with no hour, which would make it the 4th. The close rose on the 4th and fell on
  the 3rd, so the three disagree (ruling GG). No close of the warrants is on disk either.
- **GameStop** (3 Oct 2025) and **Park** (17 Jan 2017), as in B.3. Neither crosses a member hold entered to May 2024.

## C.6 DuPont, 1 Feb 2021

**Yes, the universe table's share count follows the 197,410,113 shares taken in**, from the member month as of 26 Feb 2021. It reads 538,089,014 there, from the cover dated 10 Feb 2021, which is 195,760,591 fewer than the month before. That month is as
of 29 Jan 2021, before the offer closed, so its count was right. Of the 12 member months looked at, the furthest off is 1.7%. None is over 10%, and nothing was changed.

## C.7 The checks

- **Every key and day** (`returns_cc_compare.json`): 4 changed of 3,256,220. The returns changed on 3 of them, momentum on 4 and the share count on 1. Any other difference is rounding, under 1 part in 10^15, and only in those four keys.
- **Against the lab before part B** (`returns_b_every_key_cc.json`): 57 days changed and 57 are ruled. Momentum changed on 47 of them and the share count on 18.
- **`returns_events`**: all 57 ruled days are right. **`returns_opposite`**: none is taken out twice, and as many days have nothing to explain them as before, 97. **`returns_same_company`**: nothing new.
- **One column not to be read**: in `returns_events.json` the list's own size for Aimco's day of 2019 (7.0%) is not a reading of the lab. That list was made for part A. Since part B it adds the cash twice, and now it leaves out the reverse split too. The test of
  the ruled days in the same file uses the ruled terms, and it finds the day right.

## C.8 How many member holds changed, and by how much

As in B.5: levels read from the closes, entries to May 2024, no return of a hold worked out and none joined to a signal.

| Index | Trading days | Changed by these rulings | The middle change | Changed by parts B and C | Worth more, less | The middle change | The largest | Over 5% | Over 25% |
|---|---|---|---|---|---|---|---|---|---|
| S&P 500 | 21 | 3 | 5.6% | 21 | 17, 4 | 5.6% | 51% | 13 | 3 |
| S&P 500 | 63 | 9 | 5.6% | 65 | 51, 14 | 5.6% | 126% | 38 | 12 |
| S&P 500 | 126 | 17 | 5.6% | 133 | 104, 29 | 5.6% | 126% | 80 | 28 |
| S&P 500 | 252 | 29 | 5.6% | 262 | 202, 60 | 5.6% | 126% | 156 | 57 |
| S&P 400 | 21 | 0 | None | 23 | 23, 0 | 4.4% | 138% | 10 | 5 |
| S&P 400 | 63 | 0 | None | 63 | 63, 0 | 5.0% | 138% | 30 | 15 |
| S&P 400 | 126 | 0 | None | 113 | 113, 0 | 5.0% | 138% | 57 | 29 |
| S&P 400 | 252 | 0 | None | 241 | 241, 0 | 5.0% | 138% | 125 | 60 |

- The holds these rulings changed are Starwood's, Pfizer's and Realty Income's. Each is worth more than the lab said, by 8.4% at most.
- **Momentum** changed in 36 more member months of the S&P 500: 11 each of Aimco, Pfizer and Realty Income, and 3 of Starwood. With part B's it is 179, and 231 in the S&P 400.
- None of the new ones was entered from June 2024 on.

# Part D: the tables made from the prices put right

Written on 28 Dec 2026, from 6:08pm NZ (from the clock), by rulings L1 to L4 (`research/LOG.md`, 28 Dec 2026, word for word). Parts A to C stay as they were written. No entry and no gate was run, nothing was joined to a signal and no call was
made. `tests/research/test_report_02d_d.py` holds the tables below to the result files. D.1, D.4 and D.6 were brought up to date from 8:48pm NZ the same night, for ruling L6 and the corrections D.4 names.

## D.1 Bottom line

- **The seventh build of the universe table is in use.** 115 of its 119,347 rows changed, all of names the rulings give, and it passes its four checks.
- **The control table is made again.** 412 of its 91,353 rows changed in a control, nearly all in momentum. Every changed row has a named cause.
- **The bound says that nine verdicts could still change.** None is shown to have changed. Six of the nine are there because how far a feature itself moved is not known, and is taken as far as it could be. The other three turn on the returns alone.
- **So nothing was run again, and the work stopped before any push** (ruling L4). Settled the same night, by ruling L6: the recorded results stand, and no entry is run again (D.6).
- **The 2021 to 2026 baseline hardly moves**: the S&P 500's score stays at +0.0275 (t 1.81), and the S&P 400's goes from +0.0203 to +0.0205 (t 1.49 to 1.51). Neither clears its bar of 2.00.

## D.2 The seventh build

| Index | Name | Cause | Months | In the test window | The new share count over the old |
|---|---|---|---|---|---|
| sp500 | AIV | returns | 3 | 3 | 1.03 |
| sp500 | CPAY | count | 4 | 4 | 0.72 |
| sp500 | DLTR | count | 3 | 3 | 1.14 |
| sp500 | JBHT | count | 3 | 3 | 1.26 |
| sp500 | PCG | count | 50 | 19 | 0.80 to 0.82 |
| sp400 | AA | count | 3 | 0 | Blank |
| sp400 | CBSH | returns | 23 | 19 | 1.05 |
| sp400 | GNW | count | 3 | 3 | 0.85 |
| sp400 | GXO | count | 3 | 3 | 0.66 |
| sp400 | PR | count | 9 | 3 | Blank |
| sp400 | RGA | count | 3 | 3 | Blank |
| sp400 | TR | returns | 8 | 8 | 1.03 |

- **"Count"** is a count ruled for the month: the same report's balance sheet, or none (rulings J, O and L2). **"Returns"** is a stock dividend or a reverse split put right in parts B and C.
- **MDC, CHTR and DWDP were allowed to change and did not**: no row of theirs differs.
- Each ruled count was looked up again in the very report the ruling names, and all are there. The rows were made three times over, with one more thing put right each time, and each changed row was put down to the last.
- **The average check** now lists one month alone, Caesars' of October 2020, which a ruling leaves as it is.
- Before any of this, `main` was merged and every key day was held to part C's save: of 3,256,220, none differs.

## D.3 The control table

| Index | Rows | Changed at all | Changed in a control | In momentum | In valuation |
|---|---|---|---|---|---|
| S&P 500 | 50,953 | 660 | 187 | 186 | 3 |
| S&P 400 | 40,400 | 571 | 225 | 225 | 0 |

- **The causes**: 1,221 rows by a ruled day of the returns and 10 by UAA's closes. None needed the third cause, a market cap changed. Growth and profitability did not move in any row.
- The rest moved only in the engine's own valuation, which the table keeps beside the controls and no run reads as one.
- How it was shown: each of the 34 names was scored again on the old price tables, which gave back the old rows, and then with the fixes put in one at a time, which gave the new ones.
- The old table and its result are kept as `control_table_run1`. The recorded runs name the old table by its hash, and none of them was touched.

## D.4 The bound

How far the mean IC and the t of each recorded entry could move, at 21 trading days. "By at most" is the bound on the mean. "From the returns" is the part of it that comes from the returns really moved, counted place by place. The rest is a feature's own
move, which is not known and is taken as end to end. "Could change" is held to both bars.

**S&P 500**

| Entry | Mean IC | By at most | From the returns | t | The t could be | Could change |
|---|---|---|---|---|---|---|
| WS06-BOLL | +0.0144 | 0.0069 | 0.0013 | +0.98 | +0.47 to +1.59 | No |
| WS06-GOLDEN | +0.0038 | 0.0271 | 0.0011 | +0.16 | -1.21 to +1.61 | No |
| WS06-HIGH52 | +0.0089 | 0.0311 | 0.0008 | +0.35 | -1.02 to +1.85 | No |
| WS06-INDMOM | +0.0164 | 0.4936 | 0.0017 | +0.95 | Any | Yes |
| WS06-LOWIVOL | +0.0122 | 0.0068 | 0.0013 | +0.71 | +0.29 to +1.20 | No |
| WS06-LOWVOL | +0.0126 | 0.0311 | 0.0008 | +0.45 | -0.78 to +1.84 | No |
| WS06-MACD | +0.0037 | 0.0159 | 0.0013 | +0.22 | -0.85 to +1.36 | No |
| WS06-RESMOM | -0.0083 | 0.0801 | 0.0009 | -0.32 | -5.85 to +4.75 | Yes |
| WS06-REV1M | +0.0152 | 0.0069 | 0.0013 | +0.85 | +0.43 to +1.34 | No |
| WS06-REVIND | +0.0122 | 0.1414 | 0.0017 | +0.92 | Any | Yes |
| WS06-RSI | +0.0123 | 0.0159 | 0.0013 | +0.74 | -0.25 to +1.99 | No |
| WS06-SEASON | -0.0195 | 0.0311 | 0.0008 | -1.21 | -4.28 to +0.98 | Yes |
| WS06-STEADY | +0.0054 | 0.0311 | 0.0008 | +0.27 | -1.60 to +2.27 | No |
| WS02-ACCR | -0.0150 | 0.0077 | 0.0077 | -1.43 | -2.64 to -0.59 | Yes |
| WS02-ALL | +0.0041 | 0.0027 | 0.0027 | +0.51 | +0.16 to +0.93 | No |
| WS02-CFOA | +0.0178 | 0.0021 | 0.0021 | +1.44 | +1.21 to +1.68 | No |
| WS02-DGPA | -0.0136 | 0.0047 | 0.0047 | -1.23 | -1.88 to -0.72 | No |
| WS02-GPA | -0.0020 | 0.0043 | 0.0043 | -0.14 | -0.50 to +0.19 | No |
| WS02-INVCH | +0.0017 | 0.0032 | 0.0032 | +0.15 | -0.15 to +0.47 | No |
| WS02-NOA | +0.0142 | 0.0030 | 0.0030 | +1.83 | +1.30 to +2.49 | Yes |
| WS02-PACC | -0.0045 | 0.0022 | 0.0022 | -0.42 | -0.65 to -0.20 | No |
| known_null | +0.0021 | 0.0013 | 0.0013 | +0.45 | +0.16 to +0.78 | No |
| known_null_2 | +0.0053 | 0.0013 | 0.0013 | +1.03 | +0.73 to +1.38 | No |
| P1-KNOWN-NULL-3 | +0.0116 | 0.0013 | 0.0013 | +2.80 | +2.29 to +3.41 | Yes |
| P1-KNOWN-NULL-4 | -0.0035 | 0.0013 | 0.0013 | -0.79 | -1.18 to -0.47 | No |
| WS00-H2016 | -0.0066 | 0.0304 | 0.0015 | -0.44 | -3.50 to +2.25 | Yes |

**S&P 400.** Only the 2016 to 2021 test has a verdict here. For the others the last column says whether the t could cross both bars, which decides nothing.

| Entry | Mean IC | By at most | From the returns | t | The t could be | Could change |
|---|---|---|---|---|---|---|
| WS06-BOLL | +0.0046 | 0.0086 | 0.0017 | +0.40 | -0.40 to +1.30 | No |
| WS06-GOLDEN | -0.0020 | 0.0408 | 0.0018 | -0.10 | -2.99 to +2.71 | Yes |
| WS06-HIGH52 | +0.0086 | 0.0472 | 0.0019 | +0.38 | -2.22 to +3.21 | Yes |
| WS06-INDMOM | +0.0036 | 0.5153 | 0.0024 | +0.24 | Any | Yes |
| WS06-LOWIVOL | +0.0168 | 0.0086 | 0.0017 | +1.03 | +0.47 to +1.69 | No |
| WS06-LOWVOL | +0.0132 | 0.0472 | 0.0019 | +0.56 | -1.85 to +3.29 | Yes |
| WS06-MACD | +0.0043 | 0.0224 | 0.0017 | +0.34 | -1.81 to +2.66 | Yes |
| WS06-RESMOM | +0.0096 | 0.0954 | 0.0017 | +0.51 | -13.39 to +16.38 | Yes |
| WS06-REV1M | +0.0052 | 0.0086 | 0.0017 | +0.35 | -0.26 to +1.03 | No |
| WS06-REVIND | +0.0000 | 0.1494 | 0.0024 | +0.00 | Any | Yes |
| WS06-RSI | +0.0020 | 0.0224 | 0.0017 | +0.15 | -2.00 to +2.38 | Yes |
| WS06-SEASON | -0.0275 | 0.0472 | 0.0019 | -2.09 | -9.50 to +2.50 | Yes |
| WS06-STEADY | +0.0063 | 0.0472 | 0.0019 | +0.36 | -3.38 to +4.41 | Yes |
| WS02-ACCR | -0.0053 | 0.0093 | 0.0093 | -0.46 | -1.54 to +0.42 | No |
| WS02-ALL | -0.0064 | 0.0038 | 0.0038 | -0.66 | -1.15 to -0.25 | No |
| WS02-CFOA | +0.0087 | 0.0031 | 0.0031 | +0.84 | +0.51 to +1.22 | No |
| WS02-DGPA | -0.0230 | 0.0054 | 0.0054 | -2.32 | -3.28 to -1.58 | Yes |
| WS02-GPA | -0.0083 | 0.0050 | 0.0050 | -0.64 | -1.12 to -0.23 | No |
| WS02-INVCH | +0.0049 | 0.0046 | 0.0046 | +0.42 | +0.02 to +0.90 | No |
| WS02-NOA | +0.0040 | 0.0045 | 0.0045 | +0.43 | -0.07 to +1.04 | No |
| WS02-PACC | -0.0031 | 0.0032 | 0.0032 | -0.32 | -0.71 to +0.01 | No |
| known_null | -0.0012 | 0.0017 | 0.0017 | -0.27 | -0.71 to +0.12 | No |
| known_null_2 | -0.0012 | 0.0017 | 0.0017 | -0.24 | -0.64 to +0.12 | No |
| P1-KNOWN-NULL-3 | +0.0043 | 0.0017 | 0.0017 | +0.86 | +0.48 to +1.31 | No |
| P1-KNOWN-NULL-4 | +0.0056 | 0.0017 | 0.0017 | +1.15 | +0.74 to +1.65 | No |
| WS00-H2016 | -0.0192 | 0.0383 | 0.0017 | -1.34 | -6.22 to +2.06 | Yes |

- **How to read "could change".** It is the worst case. Every unknown move is taken as far as it could go, all of them the same way in every month, with the noise bar at its lowest, or at its highest for the one that cleared, P1-KNOWN-NULL-3. How far a rerun would really move is not known, and this is not a sign that an entry works.
- **All nine could change with their bars as they stand.** None needs its noise bar to move as well.
- **The three that turn on the returns alone** are WS02-ACCR, WS02-NOA and P1-KNOWN-NULL-3. ACCR's mean is on the wrong side of what was predicted, and stays there at both ends. P1-KNOWN-NULL-3 is the noise that cleared its bar: its verdict could only
  go back to "not shown". **NOA is the one entry of a workstream whose mean is on the predicted side at both ends and whose t could reach a bar on the returns alone.** At +2.49 it is above both of its bars as they stand, the Student's of 1.98 and the noise bar of 2.25.
- **Corrected on 28 Dec 2026, at night, two sentences above.** (1) NOA's said that its t could reach a bar "only with its noise bar about 1.06 lower". That was wrong: 1.06 is the most that its noise bar could itself move, since that bar is made from the same returns, and NOA's t does not need it to.
  (2) "The noise bar at its lowest" was said of every entry. P1-KNOWN-NULL-3 had cleared, so it is held to the noise bar at its highest. No figure of the tables changed.
- **The returns really moved** in 29, 72, 137 and 261 member holds of the S&P 500 at 21, 63, 126 and 252 trading days, and in 23, 63, 113 and 241 of the S&P 400. The middle one passed 69, 64, 42 and 34 names, and 82, 50, 35 and 28.
- **47 of the 57 days reach a feature.** On the other ten only cash was put right, and the closes a feature reads did not change.
- **The 2016 to 2021 test is not run again, whatever this shows.** Its result stands as recorded.

## D.5 The 2021 to 2026 baseline

| | S&P 500: mean IC, t | S&P 400: mean IC, t |
|---|---|---|
| The latest baseline | +0.0275, 1.81 | +0.0203, 1.49 |
| The ruled price rows taken out in a copy | +0.0275, 1.81 | +0.0203, 1.49 |
| With them in | +0.0275, 1.81 | +0.0205, 1.51 |

- **With the rows taken out**: 2,902 of 2,905 values equal the latest baseline's. The other three are the commit, the pin and whether the run is on it.
- **With them in**: a month's IC moved in 19 of the S&P 500's 60 months and 57 of the S&P 400's 59, and each is a month that a ruled day of a member reaches. Commerce's dividend of every December reaches nearly every month of the S&P 400.
- **The factors**: the largest move of a mean is 0.0002, profitability's in the S&P 400 (+0.0072 to +0.0074). No factor clears its bar, before or after.
- **Not in it**: the rows of ZD, ENOV and VYX whose momentum looks back over their day keep their saved scores, since they are Phase 0's past members. With those rows left out the S&P 400's figure is +0.0202 (t 1.50).

## D.6 What was settled, and what is still a limit

1. **Settled: the 21 entries of WS-06 and WS-02 are not run again** (ruling L6, 28 Dec 2026, word for word in `research/LOG.md`). The recorded results stand, for the returns and for the market caps. The bound shows none of the nine verdicts to have changed. They could have changed in the worst case, and are named so in the closing report.
2. **A limit: for WS06-INDMOM, RESMOM, REVIND and SEASON the bound settles nothing** (ruling L6). It takes their own moves as far as they could go, so whether a rerun would read the same is not known. One thing it does give: SEASON's t reaches +0.98 at most, so its verdict could change only on the side that was not predicted.
   A narrower bound would need each feature's own value before and after the fixes. That is no return and no IC, but it is a new step.
3. **The known limits of the share counts**: Garmin's to January 2020, Caesars' of October 2020, GameStop's and Repligen's of autumn 2026, and PG&E's of July to September 2023.
4. **From part C, unchanged**: Occidental, GameStop and Park stay out by name, Kellogg and W. P. Carey stay at Alpaca's amount, and momentum shows a cash dividend as a fall.
