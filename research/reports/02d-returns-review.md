# Review of the returns fixes (report 02d, Part B)

Written on 26 Dec 2026, from 10:46pm NZ (from the clock), on branch `lead/returns-review`, started from `dff0b92`, by a reviewer who built none of it. The aim was to
prove the fixes wrong. Nothing was fixed. The method was committed before any result (`research/reviews/returns/method.md`, commit `4041ea6`). Scripts and results are in
`research/reviews/returns/`. No entry, gate, baseline or bound was run, no table was made, nothing was joined to a signal, and no call was made to Alpaca. 40 calls were
made at SEC, of the 45 allowed. No file of the data folder was changed; 40 filings were added to it, in a folder of the review's own.

## The verdict

**The 54 days are right, as far as this review could push them. Two things around them are not.**

- **Every term and day holds.** All 54 were read again from the saved filings or the vendor's lists: no ratio, amount, share basis or day differs from the ruled row.
- **Every first close holds.** All 26 companies handed out: the right company, the right day, a regular close. Where when-issued bars exist, they were not used.
- **The lab hands out what was ruled.** By the reviewer's own arithmetic all 54 days agree with the lab's within 0.05 points. Only those 54 days moved.
- **"Before" is what its name says**: the lab's code of the commit before the fixes gives that file again, value for value, over 3,256,220 key days.
- **None of the 40 unread reports read is a missed hand-out**, in either group.
- **Fault 1: the checks cannot see a wrong term.** They hold the lab to its own tables. A wrong day, ratio or close written into those tables passes every one of them: 6 of 14
  planted faults were missed, with the day wrong by up to 51 points. The report does not say so.
- **Fault 2: Aimco's two dividends are put right in the returns only.** Most of each was paid in shares and cancelled by a reverse split. Momentum's prices and the share
  count carry the reverse split and not the shares.
- **No fault found changes the return of a member hold.**

## What was done

| Step | What | Files | Result |
|---|---|---|---|
| 1 | Terms and days of all 54, read from the filings | `filing_words.py`, `step1_jobs.txt`, `own_terms.csv` | No difference from the ruled rows |
| 2 | The first closes | `own_days.py closes`, `results/own_closes.json` | 26 of 26 right |
| 3 | The six largest days left | `own_days.py window` | Four real moves, two that cannot be said |
| 4 | The lab's output | `own_days.py`, `lab_days.py`, `tree_runner.py`, `every_key.py`, `results/` | Holds, but for fault 2 |
| 5 | 40 of the 969 unread reports | `sample.py`, `sample_read.csv`, `results/sample_draw.json` | 0 missed hand-outs of 20 and of 20 |
| 6 | 14 planted faults | `plants.py`, `results/plants.json` (and `_run1`, `_run2`) | 6 missed |
| 7 | The report's words and counts | this report | Three claims not supported |

## The faults, worst first

### Fault 1 (high). The checks hold the lab to its own tables, so a wrong term, day or close in them is seen by none

- **Evidence**: `results/plants.json`. Each plant is in copies of the lab's tables; the lab's doors and its checks' own functions read the copies.

| Planted | The lab's day would be | Seen by |
|---|---|---|
| The wrong day (PNR, 2 May for 1 May 2018), the row moved alone, or with the closes, or with the ruled rows | no day at all | The door: the row carries the step of the right day |
| The wrong day, the row made on it with its step, the factor left on the right day's closes | +52.7% | `returns_events`, the comparison of every key: the factor and the day's closes no longer agree |
| **The wrong day, made wholly on it: its step and both closes of that day** | **-33.4% on 1 May, +52.1% on 2 May, for +0.4% and +1.3%** | **None** |
| A wrong ratio in the factor alone (ZD one for one; JCI one for eleven) | +25.3%; +1.6% | `returns_events`, every key |
| **The same wrong ratio in the terms and the factor** | **+25.3% for -5.0%; +1.6% for +2.5%** | **None** |
| **A wrong company's close** (KAR's own for IAA's; 4 dollars under Embecta's) | **-19.5% for +2.7%; +0.7% for +1.0%** | **None** |
| A stock dividend in the price and not in the count, by the split row | no day at all | The door refuses the row |
| A stock dividend in the count and not in the price | -4.3% | `returns_events`, every key |
| **A stock dividend in the returns alone** (new shares in `days_as_ruled.csv`, no split row) | **+0.5%, right; momentum -4.7%; count 1.00** | **None** |

- **Why**: `returns_events` works out a holder's day from `returns_b_terms.csv` and the closes in `returns_b_first_closes.json`. The fix reads the same two files. The comparison
  of every key holds a day to the same figure, and holds momentum and the share count to nothing. `returns_opposite` looks only at days where something is taken out.
- **Size**: no wrong term or close was found (steps 1 and 2), so no hold is touched today. What it costs is the claim: B.4 shows that the tables were carried out, not that
  they are right. Report 02d's "what they cannot see" names only an event nobody has listed.
- **What would put it right**: a standing check against a second reading. `own_terms.csv` and `results/own_closes.json` are one, made from the filings and every answer on disk.
  And a rule that holds momentum's day and the share count on each ruled day to its kind.
- **Not tested, said**: the pull's own check of a first close reads the saved answers and is never run again after the pull. `returns_same_company` was not asked: no plant
  is on a key that has another.

### Fault 2 (medium). Aimco: ruling BB is carried out in the returns alone

- **Ruling BB**: "The two are put right together, or not at all."
- **Evidence, the filings**: in 2019 the dividend was "$67.1 million in cash and 4.5 million shares" (0000922864-19-000003), with a reverse split of 1 for 1.03119. In 2020
  it was $8.20 a share, of which "the aggregate cash amount ... will be $0.82 per share" (0001193125-20-274940), with a reverse split of 1 for 1.23821. The shares paid and the
  reverse split cancel: the count of shares did not change.
- **Evidence, the lab**: `days_as_ruled.csv` puts the whole dividend in as the holder's return. The split-adjusted closes and `share_splits` carry the reverse split alone
  (`results/lab_days.json`: AIV's count factor 0.9697 on 21 Feb 2019; `results/every_key_pairs.json`).
- **Size, 2019**: momentum reads -2.2% on 21 Feb 2019 where the price with the shares in it rose 0.9%: 3.0 points low, in about 11 member months of the S&P 500 (March 2019
  to January 2020, by the calendar, not counted with the lab's code). The share count is 3.1% low in 2 member months: March and April 2019 use 144.26 million where 148.83
  million is used from May (the universe table, sixth build).
- **Size, 2020**: one member month, November 2020, for a feature that reads the month itself: it sees -16.1%, and $7.38 of the $8.20 came back as shares. Momentum is not
  touched: Aimco leaves the index before a window crosses the day. No market cap is touched.
- **Member holds**: none. The returns are right.
- **What would put it right**: a ruling. Either the shares of each dividend go in as a split in momentum's closes and the share count, or both years are named as a known
  limit with these sizes. Step 6's last plant shows that no check would notice either way.

### Fault 3 (low). Three claims of report 02d that are not supported

- **"The other 11 are cash"** (B.2). Aimco's two were mostly shares (fault 2). Mueller's $8.00 was, from general knowledge, $3.00 in cash and $5.00 of debentures at face
  value; no filing of it is on disk.
- **Visteon's dividend** is $43.41 in Section 5 and $43.40 in B.2. The vendor's list has 43.4.
- **"What they cannot see"** (B.4) leaves out what fault 1 shows.

### Fault 4 (low). "Before" was saved before the commit of its script

- Its time on disk is 20:14:49; commit `1748656`, which holds the script, is of 20:14:58. The script says it was saved "with the code and the tables of the commit named
  in it", and the file names no commit. So it was made from code not yet committed, or while the hook ran.
- **It changes nothing**: the tree of `1748656` gives the file again exactly (`results/every_key_same_again_before.json`: 0 of 3,256,220 rows differ).

## Step by step

### 1. Terms and days

| Rests on | Terms | The first day |
|---|---|---|
| A filing, read by the reviewer | 37 | 20 say the day or the hour outright |
| A filing gives the day it was completed, and no hour | | 8: YUM, CTXS, ASH, ZD, SPWR, MRK, IBM, CHTR. The next trading day is read into it, and the close fell that day |
| A filing gives a record or payment day; the day follows by the exchanges' rule, from general knowledge | | 3: MDC, LEN, GEN |
| Alpaca's lists alone, with the close falling that day | 17: CBSH (10), TR (4), WTW, VC, MLI | 23: those 17, and CHRD, HR, DPS, KDP, AIV 2020, BRBR |

- **The 8 "completed" days lean on the price.** The same reading put Starwood on 12 May 2016, the close fell on the 13th, and it stays out. Ruling CC says a fall does not settle
  a day. For these 8 nothing else does.
- **Lennar's day cannot be seen in the price**: the hand-out is 1.7% and the close rose 1.0 points against the market. The day is the record day less one, by rule.
- **Tootsie Roll, 4 Mar 2019**: the close fell 1.3 points against the market where 3.2 were due. The day is the vendor's.
- **Chord**: the filing's record day, 29 Jun 2022, gives 28 Jun by the ordinary rule. The close fell on 1 Jul, the vendor's day.
- **Commerce, 29 Nov 2017**: against the market the close fell only 2.4 points. Against three other banks it fell 5.3 that day and rose the next. The day is right.
- **Healthcare Realty**: the $4.82 was paid on Legacy HTA's shares. The key's bars before the day are that company's, and the old Healthcare Realty has a key of its own. Right.
- **Dr Pepper's amount is in a filing on disk** (0001104659-18-044357) that the lab did not cite.

### 2. The first closes

- Every answer on disk gives the same close, for all 26. Volume on the day is above the middle of the next five days' in every one.
- **When-issued bars exist before the day under 7 symbols**, some far from the first regular close: Maxeon 37.62 against 19.00, ZimVie 38.00 against 25.53, Concentrix 80 against
  105. The lab took the regular close each time.
- IR's bars before 2 Mar 2020 are Gardner Denver's, the company that was merged with: the right one.

### 3. The six largest days

| Day | Verdict | Why |
|---|---|---|
| SNX +12.9% | A real move | The two parts were worth 176.7 to 196.6 over the next five days, against 160.31 before |
| DWDP +10.2% | A real move | Three old shares' parts stayed at 99.6 to 102.9 over the next four days, against 91.56. Dow rose 9.7% that week |
| XPO +6.0% | A real move | The parts stayed at 148.7 to 154.7 over the next five days, against 138.69 |
| FBIN +5.5% | A real move, as far as the files show | FBHS's own key has the same 61.90. MasterBrand's first bar is regular, 25.6 million shares. The parts stayed at 62.8 to 66.4 over the next four days, while the middle key fell |
| AIV, Nov 2020, +9.5% | Cannot be said | Term and day are the filing's. Three other apartment owners rose 3.2% to 5.4% that day. $7.38 of the $8.20 is counted at face, in shares not yet paid |
| MLI +5.8% | Cannot be said | The close fell 5.75 for $8.00, and it had fallen 4.6 points against the market in the two days before. Over the three days a holder had +0.5%. What the debentures were worth is in no file |

None is a sign of a wrong term or day.

### 4. The lab's output

- **54 of 54** days: the lab's day is the reviewer's within 0.05 points. A holder's day differs by more in two, as ruling S has it: Chord 0.31 points, Healthcare Realty 0.10.
- **Momentum** agrees in all 54; it changed in 43. **Share counts** changed on 17 days, each with the same factor in momentum's price.
- **Every key day**: 54 differ by more than one part in a billion, all ruled. 20,697 more differ by less than 1 part in 10^15, all in the 41 ruled keys: rounding. No other key
  differs at all. No key day is on one side only.
- **"After" is today's lab**: 0 rows differ. With no lab code, 1,332 of 1,416 keys in "before" equal the plain price file on every day; the other 84 have a ruling or no file of their own name.
- Aimco's count factor is 0.969681 where 1 over 1.03119 is 0.969753: it is read off closes rounded to cents.

### 5. The 969 unread reports

- The list holds 974 rows, 969 reports and 954 key days. The draw is by the rule and seed of the method. 40 calls, 40 saved, none failed.

| Group | Read | Bought | Sold | Bought and sold | No deal at all | Itself handed out or merged | An exchange offer | Missed hand-outs |
|---|---|---|---|---|---|---|---|---|
| The 20 largest falls (7.9% to 9.5%) | 20 | 11 | 4 | 0 | 2 | 2 | 1 | **0** |
| 20 at random (1.0% to 4.8%) | 20 | 11 | 4 | 1 | 2 | 2 | 0 | **0** |

- **What that leaves, the largest falls**: those 20 are read and clean. Nothing is inferred beyond them; they are where a large missed hand-out would most likely have been.
- **What that leaves, the rest**: 20 clean draws of 949 still leave room for up to 130 of them (13.7%) at 95%. A sample this size shows hand-outs are not common there. It
  cannot show there are none. The fall on each one's day is under 8%.
- **Four of the 40 are not deals**: quarterly results whose header names item 2.01. Part A's 1,957 "reports of completed deals" count such filings.
- **DuPont, 1 Feb 2021**: an exchange offer. "0.7180 shares of N&B Common Stock were exchanged for each share of DuPont Common Stock accepted"; 197,410,113 shares were taken
  in. A holder who kept his shares was handed nothing, so the lab's day stands. Whether the universe table's share count follows those shares was not looked at.

### 7. The report's words and counts

- **Supported**: 54 days of 41 keys; 3,256,220 key days of 1,416 keys; the B.2 table; 43 and 17; Chord's 0.3 points; Trane's ".8824"; Aimco's two reverse splits, the $2.02, the
  $67.5 million and 4.49 million shares (the report of the quarter has 67,476 thousand dollars and 4,492 thousand shares); 30 calls at SEC and 26 at Alpaca, by the files on disk.
- **Not supported**: the three of fault 3.

## What could not be checked

- **B.5, the member holds changed**: not counted again.
- **The four checks' own runs** (`returns_events`, `returns_opposite`, `returns_same_company`): not run again in full. The controls of the plants passed for six keys.
- **The pull's check of a first close** ("28 of 29"): not run again.
- **B.3, what stays out**: read, not tested. Ruling CC's calls are not this session's.
- **What Mueller's debentures were worth, and Visteon's and Mueller's terms**: no filing on disk.
- **Member holds for Mueller's day**: not counted.

## Remarks

- **Tootsie Roll's stock dividends of 2020 to 2025 stay as $1.03 in cash** (ruling Q). So one key is treated two ways: a split until 2019, cash after. Momentum and the share
  count lack 3% a year from 2020.
- **Commerce's days of 2024 and 2025 are inside the lockbox.** They were compared as the others were, as one day's level; no hold was read.
- **Not as it should be, in this review**: the method's first line says 9:38pm and the clock read 9:37pm. The tests of `filing_words.py` were written with the code and not seen
  to fail first; one of them was wrong and was corrected. The plants were run three times, each earlier result kept, with why in the script. This report has no test of its own.
