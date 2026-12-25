# The market caps: what was measured, ruled, done, and is still a limit

Part B, first below, was written on 26 Dec 2026, from 10:03am NZ (from the clock). Part A, after it, is as it was written on 25 Dec, before anything was changed: where the two
differ, part B holds. Results are in `research/workstreams/phase_2/results/`; a test holds the tables of both to them. The rulings word for word: `research/HANDOFF.md` and
`research/archive/market-caps-handoff.md`.

# Part B: what was done

## B.0 Bottom line

- **A new universe table, the sixth build, is in use since 26 Dec 2026.** 952 of 119,347 rows changed, each put down to one ruling. 720 months lost a market cap that could not be
  trusted and 6 gained one.
- **It passes the four checks a table must now pass, and it is not free of wrong figures.** 76 member months of eight names are known to be wrong or out of date, 36 in the test window. A seventh build puts them
  right in the returns session.
- **Three more names look wrong and wait for a ruling**: Genworth, Dollar Tree and Garmin, 33 member months, all in the test window (B.4).
- **No recorded verdict rests on `market_cap`** (Section 4 of part A). No entry and no gate was run.
- **The returns are not put right.** That is a session of its own, and no entry runs before it.

## B.1 What was ruled, and what it changed

`market_caps_table_changes_run2.json`. Market cap months, both indexes:

| Put down to | Another figure | Blank now | A figure where there was none | In the test window, all |
|---|---|---|---|---|
| Ruling 1, a deal: no market cap on a count from before one completed within 24 months of an S-4 | 0 | 634 | 0 | 556 |
| Issue 2, a count waits: no market cap until it is accepted | 0 | 80 | 0 | 70 |
| Ruling 3, Carnival: the quarter's average to 7 May 2026 | 118 | 6 | 0 | 100 |
| Issue 4, transition reports are read | 43 | 0 | 6 | 49 |
| Issue 5, dated ahead: a count dated after its filing day is not read | 34 | 0 | 0 | 27 |
| Issue 3, amendments: used from the day they are filed | 22 | 0 | 0 | 20 |
| Ruling 2, Under Armour: the class A closes | 8 | 0 | 0 | 8 |

The 952nd row is Under Armour's dollar volume on 30 Dec 2016 (ruling E). Its 32 holds of part A, Section 2, now match the right returns, and the 12 across 8 Apr 2016 have none.
Johnson Controls is blank through 31 Oct 2016 in what a feature is handed. A feature is also handed where each share count came from and how old it is.

## B.2 The four checks

| Check | Result on the table in use |
|---|---|
| The table is made again from the committed code | No row differs |
| The closes beside another pull | None of 65,406 is over 0.1% off |
| Whose filings each name has | 329 cases, six names under their own new holding company, all read |
| The count beside the quarter's average | 460 months flagged: 437 read and right, 23 among the 76 known, none left |

**Permian's 8 months on the cover count are let through, not confirmed in a filing** (ruling N). They are in B.5.

## B.3 The cover count beside the same report's balance sheet (ruling L)

`market_caps_cover_beside.json`. Member months on a cover count, both indexes. Nothing was changed by it.

| | On a cover count | Can be compared | Over 5% apart | Over 10% | Over 25% |
|---|---|---|---|---|---|
| Every month | 108,651 | 69,812 | 1,720 | 1,251 | 576 |
| In the test window | 83,379 | 53,261 | 1,372 | 1,004 | 491 |

- **38,839 months cannot be compared.** In 38,525 the report has no count under the balance sheet's tag, and in 314 only an older day's.
- **Most of the months over 10% are the balance sheet's tag at fault.** It holds the shares issued, treasury shares in it (Everest, International Paper, Citrix, Occidental), or a count filed in
  thousands. Others are real: a deal or a sale of shares between the two days.
- **Every name over 10%, with its months, both counts, and which looks right, is in `research/workstreams/phase_2/market_caps_cover_list.csv`**: 436 reports. A name in both
  indexes is counted in each.

| Over 10% apart: what looks right | Names | Member months | In the test window |
|---|---|---|---|
| The cover | 121 | 1,153 | 942 |
| The balance sheet | 7 | 93 | 62 |
| Cannot be said yet | 2 | 5 | 0 |

- **How that was told.** By the report's own issued and treasury shares, the next whole quarter's average, and the next balance sheet, in a method committed before its run. It settled 744 months for
  the cover. The other 507 were read by hand afterwards, each reading held to its line's figures (`market_caps_cover_read.csv`).
- **"Looks right" is from the figures filed and not from a filing's text.** It rules nothing.
- Of the 93 months, 60 are in ruling J already: CPAY 4, GXO 3, JBHT 3 and PCG 50.

## B.4 What waits for a ruling, before the seventh build

| Name | Index | Months | In the test window | The cover, and the balance sheet | What the figures say | Reports |
|---|---|---|---|---|---|---|
| GNW (Genworth) | S&P 400 | 3 | 3 | 594,010,907 and 506,000,000 | Aug to Oct 2020, +17%. The cover is the shares issued. The covers before and after are 505 and 506 million | 0001193125-20-210759 |
| DLTR (Dollar Tree) | S&P 500 | 3 | 3 | 205,759,864 and 234,968,078 | Mar to May 2016, -12%. The covers before and after and the next average are 235 to 236 million | 0000935703-16-000127 |
| GRMN (Garmin) | S&P 500 | 27 | 27 | 208,077,418, later 198,077,418, and 187.5 to 190.3 million, filed in thousands | 27 months of Jan 2016 to Jun 2019, +4% to +10% once the thousands are out. The cover is the shares issued | 0001615774-15-003047, 0001615774-16-004243, 0001615774-17-000765, 0001615774-17-002050, 0001615774-17-004027, 0001615774-17-006096, 0001615774-18-001344, 0001615774-19-002739, 0001615774-19-006777 |
| GME (GameStop) | S&P 400 | 3 | 0 | 504,500,990 and 449,100,000 | Sep to Nov 2026, +12%. Nothing later is on disk to tell by | 0001326380-26-000055 |
| RGEN (Repligen) | S&P 400 | 2 | 0 | 63,923,738 and 56,692,755 | Oct and Nov 2026, +13%. A completed deal was reported between the two days; nothing later is on disk | 0001628280-26-068562 |

- **Garmin is listed only because its balance sheet is filed in thousands.** With that out it is under 10% in all 27 months, which ruling L calls a known limit. 23 of the 27 have a market cap in use. Ten more
  months to Jan 2020 use a cover of the same 198,077,418 shares and are not listed, being under 10%, so any ruling on it should cover all 33.

## B.5 The filing that would settle Permian's 8 months (ruling N)

| Months | The cover in use | Its report, not on disk |
|---|---|---|
| Sep and Oct 2023 | 565,955,410 | 10-Q of 3 Aug 2023, 0001658566-23-000079 |
| May to Jul 2024 | 769,949,894 | 10-Q of 8 May 2024, 0001658566-24-000053 |
| Aug to Oct 2024 | 802,536,888 | 10-Q of 7 Aug 2024, 0001658566-24-000080 |

The question for each: does the cover count both classes of share, and the quarter's average class A alone? None of the three has a balance sheet count under the tag, so B.3 cannot tell.

## B.6 What is still a limit

- The 76 months, until the seventh build. Caesars' one month stays as it is by ruling J.
- A cover under 10% from its balance sheet, and the 38,839 months with nothing to compare.
- A deal with no S-4 leaves the old count in use (Alcoa, 2024). Pinnacle's two months of 2026 stand on a count from before its deal, whose S-4 was not seen.
- Issues 9 to 11 of the review: a split's factor is not exact (71 months, by at most 0.017%); a count filed on the as-of day is used even after the close (1,210 months); and a cover can be copied from a
  year before (Cardinal Health, one quarter).
- In all, 3,426 of the 117,901 months with a price have no market cap, 2.9% (`market_caps_table_facts.json`). A blank is not a small company.

# Part A: measured before anything is changed

Written on 25 Dec 2026, from 9:15pm NZ (from the clock), on branch `lead/market-caps-review`. It answers the five questions put after the red
team's review (`research/reviews/market_caps_review.md`). Each method was committed before its result. No table, price, list or rule is
changed, no entry and no gate was run, and no call was made. Figures are from `research/workstreams/phase_2/results/`, in the file each section
names; a test holds the tables of Sections 1 to 3 to those files (`tests/research/test_report_02c.py`).

## Bottom line

- **A larger fault than the market caps turned up. The lab's returns miss some large hand-outs and splits.** On such a day the lab hands over a
  fall, or a rise, that no shareholder had. DWDP is certain. Nine more look the same and are not ruled. Section 2.
- **Under Armour's return is wrong on 32 member holds**, by up to 20.5 points. Arconic's and CalAtlantic's returns are right.
- **By itself Under Armour changes no headline verdict.** With the other names, a change cannot be ruled out for five of the 26 verdicts in the S&P
  500, nor for the old score in the S&P 400. That is what the bound cannot exclude, not what is expected.
- **The deal rules.** Rule (a) catches 41 of the 44 wrong months and blanks 2,068, of which 1,506 had a right figure. Rule (b) catches 33 and
  blanks 443, of which 137 were right.
- **No recorded entry's verdict rests on `market_cap`.** One gate row does, in part (Section 4).

## 1. Two rules for a count from before a deal

`market_caps_deals.json`. Of 115,181 member months with a market cap, both indexes, all months. "Right" is a count within 5% of the first one that
describes a day after the deal; "near" is within 1.25 times; "wrong" is further off.

| Rule | Months blanked | Right | Near | Wrong | Cannot say | Of the 44 | Of the 170 jumps |
|---|---|---|---|---|---|---|---|
| (a) any completed deal | 2,068 | 1,506 | 285 | 235 | 42 | 41 | 110 |
| (b) only after an S-4 in the 12 months before | 443 | 137 | 115 | 182 | 9 | 33 | 83 |
| (b), with 24 months | 544 | 203 | 130 | 197 | 14 | 39 | 91 |

In the test window alone:

| Rule | Months blanked | Right | Near | Wrong | Cannot say | Of the 40 | Of the 147 jumps |
|---|---|---|---|---|---|---|---|
| (a) | 1,704 | 1,256 | 231 | 202 | 15 | 37 | 94 |
| (b) | 382 | 125 | 94 | 161 | 2 | 31 | 72 |
| (b), with 24 months | 466 | 182 | 104 | 176 | 4 | 37 | 80 |

- **Together with the ruling on issue 2** (no market cap while a count waits: 88 months, 15 of the 44): (a) still 41, (b) 36, (b) with 24 months
  39. That ruling alone covers Arconic's three months and CalAtlantic's one.
- **What (a) misses**: Leidos, three months. The page of its filing list that covers 2016 is not on disk.
- **What (b) misses besides**: Columbia Banking (2; its S-4 was over a year old), Valaris (1), Pinnacle (2), and Arconic (3, a hand-out and not a
  merger).
- **Why (a) blanks so many right months**: item 2.01 covers sales and purchases for cash, which issue no shares.
- **Where they fall**: Energy most (S&P 400 6.0% of its months by (a), 1.5% by (b); S&P 500 3.2% and 1.8%).
- **Two readings settled by the lead, each counted**: an amended report (8-K/A) is not a deal (111 more months if it is, none more of the 44); a deal
  counts from its filing day (126 fewer months by the report's own day, the same 41).
- **Neither rule can be used as it stands.** Part of the filing list is not on disk for 11,687 member months, so a deal there is missed in silence. That
  needs 532 more pages from SEC for (a), one call each, and 630 for (b), whose S-4 lies a year further back.
- **A caution on "wrong".** The judge can be the balance sheet's count. For some companies that looks like the shares issued, treasury
  shares in it, and not the shares outstanding (Everest, Citrix, Eastman and Boeing, looked at by hand on one day each). So "wrong" is a little too large. The script's own list of old counts over the whole
  table, 339 months, is mostly not to be trusted for the same reason, and no conclusion rests on it.

## 2. The returns

`market_caps_returns.json` and `market_caps_returns_more.json`.

### Under Armour (UAA)

44 member holds, all in the S&P 500, have a day between 8 Apr and 6 Dec 2016 in them. Twelve hold 8 Apr itself and have no return, rightly, by the
ruling already made. **The other 32 all differ.**

| Hold | Holds that differ | Largest difference, points | The largest one: the lab's return, and the right one |
|---|---|---|---|
| 21 trading days | 8 | 20.5 | entered 1 Dec 2016: +18.53% and -1.97% |
| 63 | 8 | 13.8 | entered 1 Dec 2016: -20.44% and -34.20% |
| 126 | 8 | 13.9 | entered 1 Dec 2016: -19.52% and -33.44% |
| 252 | 8 | 9.0 | entered 1 Dec 2016: -47.82% and -56.84% |

At 21 days only the hold of 1 Dec 2016 crosses the change; the other seven are 0.1 to 4.1 points off, because the class C share did not move quite as class A.

**What the right one rests on: prices, not a filing.**
- The lab's file is the lower of the two on 166 of 169 days to 6 Dec 2016, and on 0 of 268 after.
- Read straight, one file rises 27% that night and the other falls 13%. Read crosswise, both rise, by 4% and 6%.
- The company's data file for 31 Mar 2016 gives its symbol as UA; those for 2021 and 2023 give UAA and UA. The index log has class A as UA from 2014
  and adds class C as UA.C on 8 Apr 2016.
- No filing on disk names the day. Section 5 has the two that should.

The same closes are read by every feature on prices, for as long as it looks back.

### Arconic and CalAtlantic

- **Arconic: right.** 20 member holds of AA cross 6 Oct 2016. 18 also cross 1 Nov, where the ruling gives none. The other two match a return built from
  the closes as traded, the filing's one for three and the dividends, to 0.005 points. The key ARNC begins after the split.
- **CalAtlantic: no hold touched.** Its split was on 1 Oct 2015; the first bar and the first entry are 4 Jan 2016.
- So both are faults of the share count alone.

### Any other name with a split missing

**In the share counts: none more.** Of 114,929 member months held to the companies' own restated averages, only Arconic (3) and CalAtlantic (1) lack a split
they need. First Financial Bankshares came up too: it is the count restated early that Phase 1 recorded, and its figures are right.

**In the prices: yes.**

| Key | Index | Day | The series that day | Holds touched at 21, 63, 126, 252 | What is on disk |
|---|---|---|---|---|---|
| DWDP | S&P 500 | 3 Jun 2019 | x 2.49 | 0, 2, 6, 12 | **Certain.** DuPont's one-for-three reverse split and Corteva. Both are ruled and put right under DD, and not under DWDP, the same company's other key. Right: x 1.10 |
| ENOV | S&P 400 | 5 Apr 2022 | x 0.60 | 1, 3, 6, 12 | The filing Phase 1 read names a "Distribution" the same days; only the reverse split was put in |
| VYX | S&P 400 | 17 Oct 2023 | x 0.60 | 1, 3, 6, 12 | Alpaca's typed list has a spin-off that day |
| YUM | S&P 500 | 1 Nov 2016 | x 0.70 | 1, 2, 5, 10 | An 8-K with item 2.01, its text not on disk |
| CTXS | S&P 500 | 1 Feb 2017 | x 0.78 | 1, 3, 5, 11 | The same |
| PNR | S&P 500 | 1 May 2018 | x 0.67 | 1, 3, 6, 12 | The same |
| ASH | S&P 400 | 15 May 2017 | x 0.52 | 1, 3, 6, 12 | The same |
| SNX | S&P 400 | 1 Dec 2020 | x 0.47 | 1, 3, 5, 12 | The same |
| XPO | S&P 400 | 2 Aug 2021 | x 0.61 | 1, 3, 6, 12 | The same |
| ZD | S&P 400 | 8 Oct 2021 | x 0.80 | 1, 3, 6, 12 | The same |
| WYN | S&P 500 | 1 Jun 2018 | x 0.45 | 0, 2, 6, 12 | The same |

- **Only DWDP is a finding.** The others are candidates: what each day was is read in its filing, which is a pull. They look like hand-outs of a new
  company that neither of Alpaca's series carries. WYN's day is TNL's too, the same company under a later key.
- **Two more touch no member hold but are read by features that look back**: KAR (28 Jun 2019, x 0.40) and TNL (1 Jun 2018, x 0.45).
- **One example of the size**: DWDP entered on 3 Dec 2018 for 126 days is handed over at +87.9%. The right figure is -16.9%.
- **Why nobody saw them.** Phase 1 searched for steps the series carries and no list explains. It never searched for an event the series does not carry.
- **What this search cannot see**: a hand-out worth under 10%; one reported under another item; a filing list with a page missing (359 of the keys). So the list
  is a floor. The rest of the 43 days it lists look like real moves, such as Silicon Valley Bank's failure; they were not read.
- **For the site**: a hand-out missed after 2020 can be in production's prices too. That was not looked at.

## 3. How far the recorded mean ICs could move

`market_caps_ic_bound_uaa.json` and `market_caps_ic_bound.json`. The bound takes the worst ranking there can be, month by month. No entry was run.

**Under Armour alone.** No headline verdict could change, of 26 in the S&P 500. In the S&P 400 the key was not a member in any month these closes reach.

| Entries | The mean IC moves by at most |
|---|---|
| WS-02's eight | 0.0003 to 0.0013 |
| The four known nulls | 0.0002 |
| WS-06's, but for two | 0.0015 to 0.0024 |
| WS06-REVIND, WS06-INDMOM (set against an industry) | 0.0092, 0.0116 |
| WS00-H2016, the existing score | 0.0043 |

**With every candidate day taken as wrong**, real moves among them:

| Entry | Mean IC | Moves by at most | t | t could reach | Bars | What it means |
|---|---|---|---|---|---|---|
| WS02-NOA | +0.0142 | 0.0015 | +1.83 | +2.17 | 1.98, 2.25 | Past the first bar, not the second; only if the noise bar fell as well |
| WS06-SEASON | -0.0195 | 0.0095 | -1.21 | -2.01 | 1.99, 2.23 | On the side not predicted |
| WS06-INDMOM, WS06-REVIND | +0.0164, +0.0122 | 0.1400, 0.0443 | +0.95, +0.92 | no limit | - | The bound is too loose to say anything |
| P1-KNOWN-NULL-3 | +0.0116 | 0.0008 | +2.80 | down to +2.43 | 1.98, 2.30 | A check on noise, not a signal |
| WS00-H2016, S&P 400 | -0.0192 | 0.0200 | -1.34 | -3.43 | 2.00, 2.00 | On the side not predicted |

- **The other 21 S&P 500 verdicts could not change**, WS00-H2016's among them.
- **"Could" is not "would".** The bound only says a change is not excluded. For WS02-NOA it takes the worst ranking in all 11 touched months at once, and the noise bar
  falling at the same time.
- **Not bounded**: hand-outs under 15%, and the entries on 2021 to 2026 (the baseline and P1-G1 to G8), which the days of 2021 to 2023 do reach.
- The sides of several means near zero could change too, most of them WS-06's. They are in the file.

## 4. What reads `market_cap` today

| Reader | What for | Does a verdict rest on it |
|---|---|---|
| `run_settings.read` to `harness` and `stats.size_groups` | The size-neutral row of every report | No. `PROGRAM.md` Section 6.4 gives that row figures and no verdict |
| `feature_tables.market_caps`, `features/filed.market_caps` | What a feature is handed | No. No feature has read it: WS-02 was handed the table and no member of it reads it (`features/ws_02/combined.py`); WS-06 never asked |
| `gate_checks.World`, for P1-C4 and P1-G9 | One of two controls in the incremental row on noise | **In part.** P1-C4 sets two ways of working beside each other on the same input, so a wrong value does not matter. P1-G9's incremental row passed with the table's market caps in it (11 and 21 of 400, where at most 29 and 12 to 29 are accepted) |
| `filings_coverage.py` | A count of which signals can be built | No verdict |

The existing score, its controls, `WS00-H2016` and the baseline do not read it: their valuation makes its own from the engine's share count.

**For part B**: the same file gives every run its sectors and SIC codes, and is held to one hash in `feature_tables.json`. A new table changes that hash.

## 5. The filings needed. Nothing was pulled

| To settle | Filings | Calls |
|---|---|---|
| Under Armour's symbols | 8-K of 28 Nov 2016, item 8.01 (0001336917-16-000116); 10-K of 23 Feb 2017 (0001336917-17-000017) | 2 |
| What Carnival's cover count leaves out | 10-Q of 27 Mar 2026 (0000815097-26-000037), 8-K of 7 May 2026, item 2.01 (0001104659-26-057200), 10-Q of 26 Jun 2026 (0000815097-26-000096) | 3 |
| Carnival's count for every month, if read report by report as Visa's is | Every 10-K and 10-Q in use, 29 Jan 2016 to 29 Sep 2026 | 43, two of them above |
| Not asked, but Section 2 needs it: what the ten candidate events were | One 8-K each for YUM, CTXS, PNR, ASH, SNX, XPO, ZD, VYX, KAR and TNL with WYN; ENOV's is on disk | 10 at SEC, then the new companies' first closes at Alpaca, about one each, counted in a dry run |

## What needs a ruling

1. **Issue 1**: (a), (b), (b) with 24 months, or neither. And the 532 or 630 pages, without which any of them misses deals in silence.
2. **DWDP**: give the key the two rulings DD already has.
3. **The candidates**: the 10 SEC calls to read what they were.
4. **Under Armour**: the 2 calls, then a ruling on the price piece.
5. **Carnival**: the 3 calls.
6. **The recorded entries.** Their returns had these faults in them. Nothing is run again without a word on it.
