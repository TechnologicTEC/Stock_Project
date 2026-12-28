# The review of the returns fixes: the method, before any result

Written on 26 Dec 2026, from 9:38pm NZ (from the clock), on branch `lead/returns-review`, started from `dff0b92`, the
last commit of `lead/returns`. The reviewer built none of what is checked. The aim is to prove the fixes of report
02d's Part B wrong. Nothing is fixed here.

Read before this was written: `RULES.md`, the returns section of `HANDOFF.md` with rulings Q to CC, report 02d, the
last entries of `LOG.md`, the lab's price door (`research/lab/prices.py`, `days_as_ruled.py`), the ruled tables
(`returns_b_ruled.csv`, `returns_b_terms.csv`, `returns_b_said.csv`, `returns_b_decided.csv`, `days_as_ruled.csv`),
and the scripts `returns_b_every_key.py` and `returns_b_filings.py`. No result file of Part B was opened but for the
layout of two (`returns_ways.json`, `returns_b_first_closes.json`: their field names and one row each).

## What is never done here

No entry, gate, baseline or bound is run, no table is made, nothing is joined to a signal. No call to Alpaca. No
file of the data folder is changed; the only new files there are the filings of step 5, in a folder of their own
(`raw/edgar_phase1/filings_read/returns_review/`), so the lab's count of its own whole filings stays 30.
`returns_b_filings.py` is not changed, ruling CC's six calls are not made, and the main folder is left as it is.
Every figure is a level on two days that follow each other, or a count.

## What counts as a fault, and its size

- **A fault**: something in the fixes, the tables or the report that is wrong, shown from a filing, a price file or
  the lab's own output. Its size is the points by which the lab's day is off a holder's, and the member holds that
  cross the day (entries to May 2024, both indexes, 21, 63, 126 and 252 trading days, counted with the lab's own
  membership table; no hold's return is worked out).
- **High**: the day is off by more than 1 point and crosses a member hold (the owner's line of 8 Dec), or a check
  that is said to see a kind of fault does not.
- **Medium**: off by 0.05 to 1 point; or over 1 point with no member hold; or a claim of the report that is wrong in
  substance; or evidence said to be a filing's that is not.
- **Low**: a count or a word that is off and changes no price.
- **A remark**: something that is right, or within the rulings, and worth knowing. It is listed apart.
- "Could not be checked" is said for each thing, with why.

## Step 1. Terms and days, all 54

For each row of `returns_b_ruled.csv` the saved filing is opened by a script of the review
(`research/reviews/returns/filing_words.py`): it strips the mark-up and prints the sentences around the words that
give a rate, an amount of cash, a record day, a payment day and a first day of trading. The reviewer reads those
and writes one row of `own_terms.csv`: what one old share became (new shares), what was handed out for one old
share and for one share as it is after the day, the cash and the shares it is counted on, the first day without the
hand-out, and what the row rests on: **a filing** (the sentence gives it), **Alpaca alone** (only the vendor's list
gives it), or **general knowledge** (neither). The lab's `returns_b_said.csv` is compared only after.

The first day without a hand-out is read by these rules, each said in the row:
1. "regular way" trading of the new company begins on D, or the hand-out is effective at 12:01 a.m. on D: D.
2. It is completed after the close of D-1 (5:00 p.m., 11:59 p.m.): the next trading day.
3. A dividend with only a record day R, under 25% of the price: R less two trading days until 4 Sep 2017, R less
   one from 5 Sep 2017 to 27 May 2024, R itself from 28 May 2024. This is the exchanges' rule, from general knowledge.
4. A hand-out of 25% of the price or more: the first trading day after it is paid (the exchanges' due-bill rule,
   general knowledge).
5. Beside each: the day on which the close as traded fell. A price does not settle a day (ruling CC); it can
   contradict one.

**A fault**: a rate, an amount, the shares it is counted on or the day differs from the ruled row; or a row said
to rest on a filing rests on Alpaca or on general knowledge.

## Step 2. The first closes, all 29

From `returns_b_first_closes.json` and the price files on disk, with no call: (a) the company: the symbol, and where
the new company is one of the lab's keys, its close that day in the lab's own raw file must equal the close used;
(b) the day is the row's day; (c) a regular close: no bar under the symbol before the day unless the company
already traded; volume on the day; the open; and the closes of the next five days where on disk. A when-issued
price would show as bars before the day, or a first "close" out of line with the days after.
**A fault**: another company's bar, another day's close, or a price from before regular trading.

## Step 3. The six largest days left

SNX +12.9%, DWDP +10.2%, AIV (3 Nov 2020) +9.5%, MLI +5.8%, XPO +6.0%, FBIN +5.5%. For each: the day worked out
again from the terms of step 1 and the closes as traded; the close before held to the company's other key where it
has one; the middle move of every key that day; the value of the two parts over the next five trading days (a bad
first close shows as a jump back); what the filing says on how and when it was paid; and what day or term would
make the day ordinary. **The verdict is one of**: a real move, a sign of a wrong term or day, cannot be said.
Only the second is a fault.

## Step 4. The lab's own output

1. **Is "before" what its name says?** Its time on disk against the commits. Then the tree of the last commit before
   the fixes (`1748656`) is exported to a scratch folder and its own code is run on the data folder for every key; the
   result must equal `returns_part_b_before.parquet` value for value. Beside that, with no lab code: for every key with
   one price file and no ruling at all, the day in "before" must equal the ratio of the fully adjusted file's closes.
2. **Is "after" today's lab?** The lab's code at this commit, run again for every key, against
   `returns_part_b_after.parquet`.
3. **Every fixed day by the reviewer's own code** (`own_days.py`: it reads the raw price files and `own_terms.csv`,
   and imports nothing of the lab's but its paths): a holder's day, the day momentum should see (the close as traded
   over the close before, times the split and less the hand-out, with no cash in it), and the share-count factor.
   Compared with what the lab hands out through `prices.stretches_for` ("all" and "split"), `prices.share_splits`,
   and across the day through `returns.forward_return`, the door a hold is read from.
4. **Every key day, before against after**, by the reviewer's own comparison: any figure that differs at all (not
   only over one part in a billion), any key day on one side only, and any blank.

**A fault**: "before" is not the lab of before the fixes; a ruled day off the reviewer's by more than 0.05 points; a
day changed that no ruling names; a split in the price and not in the share count, or the reverse, where the ruling
asks for both (the 15 stock dividends, Charter, DWDP's reverse split); a hand-out's factor in a share count.

## Step 5. The 969 unread reports: the draw, fixed now

- **The list**: `returns_ways.json`, `deals.each`: 974 rows, 969 reports (accession numbers), 954 key days.
- **A report's fall**: for each of its rows, one less (the key's day in `returns_part_b_after.parquet`, the fully
  adjusted one, over the middle value of that figure across every key with a bar that day). A report's fall is the
  largest of its rows'. Part A read the same levels on every day to 2026; no hold and no signal is touched.
- **Group 1**: the 20 reports with the largest fall; ties by accession number, smallest first.
- **Group 2**: of the other 949, sorted by accession number, `random.Random(20261226).sample(rest, 20)`.
- **The calls**: one for each report, the whole filing as sent, by the address `returns_b_filings.py` uses; a file
  already on disk in the review's folder is not asked for again. **At most 45 in all, second tries counted**: the
  script writes each try into a ledger file before it is made, and refuses the 46th. A dry run first, counting with
  the function that fetches, inside `no_network_on_a_dry_run`. 0.11 s apart, one script, only `EDGAR_USER_AGENT` read.
- **Reading**: the text of item 2.01 and of the press release, by the same script as step 1. Each report is put in
  one class: the company bought something; it sold something for cash or shares it kept; it was itself bought or
  merged; **its holders were handed something** (shares, warrants, cash in kind); cannot be said.
- **A missed hand-out**: holders of the key were handed something worth 1% of the price or more, on a day within ten
  trading days of the fall, and the lab's tables carry nothing for the key on that day.
- **What is said after**: the count in each group. For group 2, the largest share of the other 949 that 20 clean
  draws still leave room for at 95% (exact, without replacement). For group 1 nothing is inferred beyond the 20.

## Step 6. Planted faults that Part B did not try

In copies only, in a folder that is thrown away; the lab's doors read the copies for the one key, and the lab's
own checks are asked (`returns_events`, `returns_opposite`, `returns_same_company`, the comparison of every key
held to `returns_b_ruled.csv`, the pull's check of a first close, and the price door's own errors). First each key
with nothing planted, which must pass. A plant is **missed** when no check says anything it does not say of the
control. Which files a plant is written into is fixed in `plants.py`, committed before it is run.

| Plant | Where | Two forms |
|---|---|---|
| A right ratio on the wrong day | PNR: 1 May 2018 moved to 2 May 2018 | in the fix table alone; in the fix table and the list of events both |
| A wrong ratio | ZD: one Consensus share for each, not for three. JCI: one Adient share for eleven, not ten | in the factor alone; in the terms and the factor both |
| A stock dividend in the price and not in the share count | CBSH, 30 Nov 2016 | and the reverse: in the count and not the price |
| A wrong company's close | KAR: IAA's close replaced by KAR's own of the day. BDX: Embecta's replaced by a close 4 dollars lower | in the result file of the closes |

## Step 7. The report's words and counts

Every sentence of Part B with a figure or a claim, and each sentence of Part A that Part B rests on, is held to
the result files and to what steps 1 to 6 measured: supported, not supported, or cannot be checked. The same for
what it says cannot be seen.

## The records

`research/reports/02d-returns-review.md`: the verdict first, then each fault with its evidence, size, holds and what
would put it right, worst first; remarks apart; what could not be checked. Scripts and results in
`research/reviews/returns/`. A commit after each step, the time of each hook run in the log, no push.
