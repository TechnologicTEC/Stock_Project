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
