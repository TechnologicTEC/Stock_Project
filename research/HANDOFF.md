# Research hand-over: the market caps, the sixth build passes its checks and is NOT YET IN USE, a fresh session goes on; and what a workstream starts from

**No workstream starts before the returns are put right** (the owner, 25 Dec 2026). WS-01 waits for that and for part B.

Brought up to date 26 Dec 2026, from 8:18am NZ (from the clock), by the lead, on branch
`lead/market-caps-review`. **The next section is where the work stands.** WS-02, quality, is closed and on `main`: all eight
entries not shown. What it leaves for the lead is under "The lead's open list". The faster hook is on `main` too.
The section after the next, on the filed figures, is as it was on 24 Dec 2026. After it comes what holds for any workstream, and last the
section on WS-02. The standing rules are `research/RULES.md`; the
protocol is `research/PROGRAM.md` Section 6. Where this note and the registry,
`LOG.md` or `CHANGELOG.md` disagree, they win.

## The market caps: the sixth build passes, and a fresh session puts it in use

**In one line**: rulings E, F, G, I, K and M are in the code; the four checks pass on the sixth build and every one of its 952 changed rows is allowed by a ruling. **It is still not in
use**: the session stopped near its limit of tokens, before any file in the data folder was touched. Nothing is pushed.

### What the next session does, in this order (written 26 Dec 2026, from 9:10am NZ, from the clock)

Work on this branch in this worktree, with `RESEARCH_DATA_ROOT` set to the main folder's `research/data`, and no other session on the data folder. Read `RULES.md`, this section and the last entry of `LOG.md`.

1. **The table in use.** In `panels/phase1/` of the data folder: `universe_<index>.parquet` renamed `_build5`, then `_build6` renamed to `universe_<index>.parquet`. Hold both to their hashes before and after (the fifth's are in
   `results/feature_tables.json`, the sixth's in `market_caps_checks.SIXTH_BUILD`). Rename `results/feature_tables.json` to `feature_tables_run1.json`, run `feature_tables_record`, and commit all of it at once:
   between the two the lab refuses the table, by its hash. **Ruling M's rule in that script is written and tested, and has not been run.** Until this branch is merged, `main` refuses the new table too.
2. **Ruling L**, its method committed first. The balance sheet's count of a report is the one under `CommonStockSharesOutstanding` with the same accession and the latest day; SEC's file repeats older days in later reports.
3. **Issues 9 to 11** as known limits; **13 and 14** (the README, the skill, `MARKET_CAP_LIMIT`) from the new table's own figures, with the 76 months; any known limit here that is no longer true.
4. **Report 02c**: what was ruled, done, found, and is still a limit. `tests/research/test_report_02c.py` holds its tables.
5. **The baseline**: say first what can reach it, commit its rule, run it once, hold it to `faster_hook_...` (`baseline_faster_hook_rerun.py` and `_compare.py` are the pattern).
6. **This file made shorter**: the settled sections on the market caps and the filed figures word for word to `research/archive/`, a few lines and a link for each. Rulings I to L stay here in full, for the returns session, with
   the table of the eight names. That session stays first on the lead's open list, and its list gains: the seventh build by ruling J, the dry run for PG&E's filing, and ruling L's list.
7. The log and the changelog; the search of the branch's commits; the push command and the pull request's text, with no attribution. No push.

**Results of the last run** (from commit `5cd34e5`): `market_caps_check_<name>_build6_run3.json` and `market_caps_table_changes_run2.json`, which differs from the first run only in Under Armour's cell of 30 Dec 2016, now allowed.
Beside the average: 460 flagged, 437 let through as read, 23 of the 76 known months, none left. The check lists all 76 under "known to be wrong, for the seventh build" on the sixth build alone, told by its hashes
(`market_caps_known_wrong.csv`). On any other table each must hold what ruling J names, or it fails; CZR's month stays as it is. If PG&E's filing says otherwise than ruling J expects, that file's rows change by a ruling.
**Permian's 8 other flagged months**, on the cover, are let through on the run of its counts and not on a filing's text. Ruling N, next, keeps them so on this branch. Their three rows in `market_caps_average_read.csv` are marked.

### Ruling N, word for word (the owner, 26 Dec 2026)

> N. Permian's 8 months on the cover count stay let through for this branch, marked "not confirmed in a filing". They go on ruling L's list for the returns session, with the filing that would settle them.

The months are Sep and Oct 2023, May to Jul 2024 and Aug to Oct 2024. What would settle each is the text of the report whose cover is used: 10-Q of 3 Aug 2023 (0001658566-23-000079), of 8 May 2024
(0001658566-24-000053) and of 7 Aug 2024 (0001658566-24-000080). None of the three texts is on disk: 3 calls at SEC, in the returns session, after a dry run.

### Rulings I to M, word for word (the owner, 26 Dec 2026). They answer the eight names below by way A

> A, with these rulings. Record them word for word first. If this session is past 400,000 tokens, commit them and stop: a fresh session goes on.
>
> I. The sixth build goes in use as it stands. The 76 months are a known limit, by name and month. The average check lists them under their own heading, "known to be wrong, for the seventh build", and never as read and right. It passes only while nothing else is left, and it must fail if one of them is still wrong after the seventh build.
> J. The seventh build is made once, in the returns session, after its last fix. For it:
>    - CPAY, GXO and JBHT: the same report's balance sheet count, for the months listed;
>    - PCG: the balance sheet's count, for every month whose cover counts the extra shares, once a filing says what they are. The dry run for that filing goes to the returns session;
>    - RGA, PR and AA: blank in the months listed;
>    - CZR: left as it is. The count was right for its day.
> K. The earnings test added to ruling F stands.
> L. After the table is in use, measure and change nothing: for every member month on a cover count, compare it with the same report's own balance sheet count, on the files on disk. Commit the method first. Give how many months differ by over 5%, 10% and 25%, in all and in the test window. List each name over 10% with its months and both counts, and say which looks right where the filings on disk show it. Under 10% is a known limit. This list goes to the returns session for rulings before the seventh build. It does not stop this branch.
> M. feature_tables_record.py: its rule may say that the market cap counts move by exactly 720 blanks and 6 new figures, and by nothing else.
>
> Then go on with steps 2 to 8 of the starter, in order: ruling E's line and the comparison run again, the table in use, ruling L, the known limits and the words, report 02c, the baseline, the shorter hand-over, the log and the changelog. The hand-over keeps rulings I to L in full, for the returns session. WS-01 does not start on the sixth build.
>
> Search the commits for what RULES.md keeps out, then give me the push command and the pull request's title and description, with no attribution. Stop. No push.

### What needed a ruling (26 Dec 2026)

The check now flags every member month outside its band, with no line of six months and no name let through whole. It flagged 460 more than another scale explains. 429 are let through, each
row with its filing (`market_caps_average_read.csv`). **31 of eight names are left**. Six of the eight have five flagged months or fewer, which the old line hid; PR and CZR were let through whole, as names the review had read:

| Name | Months wrong | In the test window | What the table uses | What the filings on disk say | Off by |
|---|---|---|---|---|---|
| CPAY (FleetCor) | Nov 2018 to Feb 2019: 4 | 4 | 122,850,784, the cover | That is the shares issued. The same report's balance sheet: 88,648,486 outstanding | +39% |
| GXO | May to Jul 2023: 3 | 3 | 181,072,412, the cover | The same report's balance sheet: 118,889,000. The covers before and after: 118.8 and 118.9 million | +52% |
| JBHT | Feb to Apr 2021: 3 | 3 | 83,657,096, the cover | The same report's balance sheet: 105,653,644. The covers before and after: 105.7 million | -21% |
| RGA | May to Jul 2020: 3 | 3 | 79,137,758, the balance sheet | That is the shares issued, filed with no treasury shares. The report before has 16,481,656 of them, so 62,656,102 | +26% |
| PCG (PG&E) | Oct 2022 to Nov 2026: 50, of which the check sees 5 | 19 | the cover, 2.47 to 2.68 billion | Each cover since Jul 2021 is 477.7 million over the same report's balance sheet (506 million once). What those shares are is in no filing read here | +22 to +25% |
| PR (Permian) | Feb to Apr of 2024, 2025 and 2026: 9 | 3 | 540,789,758 in 2024, the balance sheet | The covers before and after give 566.0 and 769.9 million. Likely class A alone against both classes; not read in a filing. The 8 other flagged months, on the cover, look right | -30% in 2024 |
| AA (Alcoa) | Aug to Oct 2024: 3, of which the check sees 1 | 0 | 179,559,688, of 29 Apr 2024 | From before the deal reported on 1 Aug 2024 (item 2.01). It had no S-4, so ruling 1 does not reach it. 258,360,908 on 31 Dec 2024 | -31% |
| CZR | 30 Oct 2020: 1 | 1 | 160,833,608, of 31 Jul 2020 | Right for its day. The next cover, of 30 Oct, is 208,277,138: shares were sold in between | -23% |

**That is 76 member months, 36 of them in the test window.** The months and the sizes were counted by hand from the table and SEC's facts on disk; the flagged ones are in
`market_caps_check_average_build6_run2.json`, `to_read`. None is the sixth build's doing: the fifth, in use today, has the same counts. No recorded verdict rests on `market_cap`
(report 02c, Section 4). Six of the eight (all but PCG and AA) were in the deal measurement's list of 170 jumps; only the 20 largest jumps had been read.

**The two ways that were put to the owner, who chose A (rulings I to M, above):**
- **A, the lead's suggestion.** Put the sixth build in use as it stands, with these 76 months named as a known limit and let through as such, and correct them in one seventh build in the returns session, after its last fix.
  These months are the same in the table in use today, and that one lacks the 952 rows the rulings of 25 Dec put right.
- **B.** Rule each count now (the balance sheet's for CPAY, GXO, JBHT and PCG; 62,656,102 for RGA; a blank for PR, AA and CZR), and make the table a seventh time before any is used. The starter said not to make it again.

**What the check still cannot see**: a count wrong by less than a quarter. PG&E's 45 other months came to light only because five crossed the line. How many more names have a cover that differs from its own balance sheet was not measured.

### What came out of the four checks before rulings I to M (26 Dec 2026, from commit `f977919`, each `market_caps_check_<name>_build6_run2.json`)

| Check | Result |
|---|---|
| rebuild | Passes: no row differs |
| close | Passes: none of 65,406 closes is off |
| filings | Passes: all 329 cases are six names under their own new holding company (ASH, NWE, PRG, SWX, XRX, XOM), read and let through (`market_caps_filings_read.csv`). Another company's filings planted: told in all 21 plants |
| average | **Does not pass**: the 31 months above. 568 months pass as another scale. A count planted a thousand times off is caught in 212,049 of 212,468; the 419 others are hidden by an average that is itself a thousand times off, and are named |

- **What was added to ruling F, stricter than its words**: net income over earnings per share must not side with the average. A company whose every count is a thousand times too large agrees with itself, and only this tells it.
  Planted that way, 103,088 of 106,234 are caught; the rest were not looked at one by one. 29 of the 568 had no earnings to ask.
- **What neither check can do**: the filings check reads no count, so a wrong scale is not its to see. Beside the average, another company's count is told only where the two are not of a size (89,931 of 105,972).
- The first lists, before anything was read, are kept as `market_caps_check_average_build6_to_read.json` and `market_caps_check_filings_build6_to_read.json`.

### Rulings E to H, word for word (the owner, 25 Dec 2026)

> None of the three as written. These are the rulings.
>
> E. Ruling B also allows adv_dollar for UAA on 30 Dec 2016, and nothing more.
> F. The check beside the quarter's average: a month passes as "another scale" only if both hold: the two differ by about a thousand or a million times, within the check's own band once that is taken out; and the lab's count is the one in line with the same company's other filed counts, so that the average is the one at fault. Every other flagged month is read, and let through by name, months and cause.
> G. The check of whose filings: write out all 329 months, not the first 200. Read each name once against its filings, and let it through by name, company number and months. A new month or another number is flagged again.
> H. For F and G you need not stop for a case where the lab's figure is right and the filing that shows it is named. Stop for any market cap that is wrong, any company that is not the index member, or anything known too early.

### What the three were about (as they stood on 25 Dec 2026; F and G are carried out since)

1. **Under Armour's `adv_dollar` on 30 Dec 2016** moved too, from 112.2 to 135.1 million dollars. Ruling B allows the 8 as-of days to 30 Nov "and nowhere else". It is an
   average over 21 trading days, so on 30 Dec it still reaches back over class A's bars to 6 Dec. The new figure is class A's own. Nothing else moved that day.
   Ruling E allows it; `not_allowed` in `market_caps_table_changes.py` does not know that yet.
2. **The check beside the quarter's average: 23 names nobody has read.** CHD, COP, DLR, FLIR, KO, MCD, TER; AIRC, ASH, ATGE, BYD, CNX, KEX, NBR, NNN, NTNX, OHI, PB, QCP, RGEN, ROL, SYNA,
   VMI. None is this table's doing: no market cap of theirs in those months differs from the fifth build's. In 18 of the 23 every such month is off by about a thousand or a
   million times, so one of the two was filed in thousands or millions; so are 49 of COP's 52, 26 of ASH's 29, 12 of BYD's 15, 56 of RGEN's 57 and 3 of PB's 6. The review
   counted such months in one figure, 539; the check's rule, written before the run, did not set them apart. (The counts of months at
   another scale were made by hand, within 6% of the thousand or the million, and are in no result file. Nobody checked which of the two figures is at fault: ruling F asks for that.)
3. **The check of whose filings: 329 member months not read before.** The first 200, which is all the result file keeps, are of four names: ASH 123, SWX 38, NWE 38, PRG 1. The company
   numbers are the same in both builds, in every row. These names changed company number, and the filed figures join both companies' filings where this table has the later number
   alone. That is the likely reason, not a checked one: no filing of theirs was read for it.

**What was left then** (the list that holds now is at the top of this section): ruling E in `not_allowed` of `market_caps_table_changes.py`, tests first, and that comparison run again under a new name; the fifth build's files renamed `_build5` and the sixth put under
`universe_<index>.parquet` (the folder is shared: until this branch is merged, `main` will refuse the table by its hash); `feature_tables_record.py` run again, its earlier result renamed first; issues 9
to 11 written down as known limits; issues 13 and 14 (the README, the skill, `MARKET_CAP_LIMIT`) from the new table's figures; report 02c; the baseline (say first what can reach it, commit its rule,
run it once); then the search of the commits, the push command and the pull request's text.

### What came out (25 Dec 2026)

| | Result |
|---|---|
| Ruling 7 | Of 2,915 values none moved but the commit's name (`market_caps_ic_bound_uaa_run2.json`) |
| The SEC calls | 2, 3 and 770, each after its dry run. 718 pages were what today's table needs; the other 52 cover a month whose count changes |
| Ruling 1, on the full lists and the old table | 575 of 88,046 member months of the test window blank (0.65%), 42 of the 44 caught. Within its limits (`market_caps_deals_full_lists.json`) |
| Ruling 2 | Confirmed by the 10-K and the 8-K, cited in `price_pieces.csv`. Three rows for the key. All 32 holds match the right returns, and the 12 across 8 Apr 2016 have none |
| Ruling 3 | Confirmed: the cover count leaves out Carnival plc's 189,015,637 shares, and the two became one on 7 May 2026. 29 May 2026 is blank by ruling 1: its count is of 19 March |
| The sixth build | 952 of 119,347 rows changed. No row is touched by more than one ruling, and every row is accounted for (`market_caps_table_changes.json`) |

| Put down to | Another figure | Blank now | A figure where there was none | In the test window, all |
|---|---|---|---|---|
| Ruling 1, a deal | 0 | 634 | 0 | 556 |
| Issue 2, a count waits | 0 | 80 | 0 | 70 |
| Ruling 3, Carnival | 118 | 6 | 0 | 100 |
| Issue 4, transition reports | 43 | 0 | 6 | 49 |
| Issue 5, dated ahead | 34 | 0 | 0 | 27 |
| Issue 3, amendments | 22 | 0 | 0 | 20 |
| Ruling 2, Under Armour | 8 | 0 | 0 | 8 |

The 952nd row is Under Armour's cell of 30 Dec 2016 (ruling E). By itself the deal rule blanks 653 months and the waiting rule 88. Issue 12 is on what a feature is handed (`market_cap_blank.csv`); the deal rule blanks
the same two months in the table. The rebuild and the closes pass: no row differs when made again from the commit, and none of 65,406 closes is over 0.1% off beside the other pull.

**Two slips, both kept on record.** The table was made before its script was committed: the hook had refused the commit, and the build was already queued. It was not made
again; the rebuild from the commit gives every row. And one new script was first put together with a shell command and not the file tools.

**In force on this branch already**: the lab's returns read class A's closes for UAA. Ruling 5 holds for that.

Worktree `.claude/worktrees/market-caps-review`. The review is `research/reviews/market_caps_review.md`; its files are not edited.

- **The lab's returns miss some large hand-outs and splits.** DWDP lacks what DD has for 3 June 2019. ENOV, VYX, YUM, CTXS, PNR, ASH, SNX, XPO, ZD and WYN look the same on
  one day each and are not ruled. UAA's closes from 8 Apr to 6 Dec 2016 look like the class C share's. **An entry on prices or returns that reads these names reads
  them wrong, until they are ruled.**
### The rulings on part A, word for word (the owner, 25 Dec 2026)

> Rulings on part A. If this session is past 400,000 tokens, record these in
> the hand-over, commit, and stop: a fresh session does part B.
>
> 1. Issue 1: rule (b) with 24 months. Months it still misses are a known
>    limit: name them. Go for the missing pages of SEC's filing lists,
>    after a dry run, if it counts no more than 900 calls. Over that, stop
>    and bring the count. Then measure the rule again on the full lists.
>    Bring it to me if it blanks over 1% of the member months in the test
>    window, or catches fewer than 39 of the 44.
> 2. Under Armour: go for the 2 SEC calls. If a filing confirms that class
>    A traded as UA until the change and as UAA after it, give the key UAA
>    the class A closes on both sides, citing the filing. The ruling on
>    8 Apr 2016 stands. If the filing says anything else, stop. This is the
>    only price changed in this session.
> 3. Carnival: go for the 3 SEC calls. If they confirm that the cover count
>    leaves out Carnival plc's shares, use the quarter's average until the
>    day the two companies became one, and the cover count after it, by the
>    lab's usual rules. If not, stop. The 43 calls are not made.
> 4. DWDP, the ten candidates, KAR and TNL are left for a session of their
>    own on the returns. Fix none here. Put them first on the lead's open
>    list, with these points for that session:
>    - DWDP gets DD's two rulings. Check every ruling on prices for other
>      keys of the same company that lack it;
>    - the 10 SEC calls are approved. First closes at Alpaca wait for a
>      dry run and a go;
>    - search wider for events the series lacks, down to 1% of the price:
>      the spin-off tags in SEC's facts on disk, item 2.01 on the full
>      filing lists, and SEC's quarterly form indexes for Form 10-12B, as a
>      dry run first.
> 5. Recorded entries stand, and nothing is run again now. Record this rule
>    before any return is put right: after the last fix, the bound is made
>    again with the confirmed events only. If a verdict could still change,
>    it comes to me. If anything is then run again for this reason, all 21
>    entries of WS-06 and WS-02 are, once each in both indexes, whatever
>    they showed, with the old reports kept. It is a correction of data and
>    not a new test.
> 6. Add to the Phase 4 list: whether production's prices miss the same
>    events, and what that does to the site's momentum score.
> 7. The Under Armour bound was run before its script's last change was
>    committed. Keep that file, run it again from the commit, and say
>    whether any figure moved.
>
> Then do part B as already ruled. Make the table once, after rulings 1 to 3
> are in. The baseline must still equal faster_hook_... in every value but
> the commit's name: say first whether anything here can reach it. No
> workstream starts before the returns are put right, and the hand-over
> says so. Search the commits for what RULES.md keeps out. Commit, then give
> me the push command and the pull request's title and description, with no
> attribution. Stop. No push.

### Four more rulings, word for word (the owner, 25 Dec 2026)

> A. Ruling 5 goes into RULES.md before any price is changed.
> B. Under Armour's correction may also change close and adv_dollar, for
>    the key UAA on the 8 as-of days from 29 Apr to 30 Nov 2016 and nowhere
>    else. Show these apart. Either way of writing it is fine if the ruling
>    on 8 Apr 2016 still gives no return across that day, and all 32 holds
>    match the right returns in market_caps_returns.json.
> C. The control table is not made again here. Put on the lead's open list
>    that the returns session makes it once, after its last fix, and that
>    no entry runs before then.
> D. A ruling in share_class_rulings.csv may carry a day from which it
>    holds, tests first. Rows with no day must read exactly as before.
> Pinnacle's two months are a known limit.

### Part B's list, as first ruled, word for word

> - Issue 2: no market cap while a count waits. Nextracker stays blank.
> - Issue 3: an amendment filed by the day replaces the first value.
> - Issue 4: read 10-KT and 10-QT, for share counts only.
> - Issue 5: do not read a count dated after the day it was filed.
> - Issue 12: Johnson Controls is blank through 31 Oct 2016 too.
> - Issue 8: add the four standing checks. They run when the table is made,
>   not in the hook.
> - Hand features share_count_source and share_count_age_days too.
> - Issues 9, 10 and 11 are known limits: write them down.
> - Issues 13 and 14: correct the README, the skill and the limit that a
>   report prints, from the new table's own figures.
> Tests first, each seen to fail. Make the table to a new file and show
> that no column changes but those of the market cap, with every changed
> row put down to one ruling. Keep the old table. No price is changed
> without a ruling, and nothing recorded is run again. At the end, run the
> baseline once and hold it to faster_hook_..., with its rule committed
> first.
> Also add WS-02 to CLOSED in research/lab/hook_set.py, tests first, in a
> commit of its own.
> Commit each step, and stop before any push.

### What is done, and what is not

| | State |
|---|---|
| Part A: five measurements, report 02c and its test, the log, the changelog | Done, `5b0d8b4` to `16ee32e` |
| The rulings above, in this file; their point 4 on the lead's open list | Done, in the commit that holds this line |
| Rulings 1, 2, 3, 7, A, B, C and D | Done, but for the one cell of ruling B (above) |
| Ruling 5, the rule on running entries again, as a line in `RULES.md` | Done, in the commit that holds this line, before any price was changed |
| Ruling 6, the Phase 4 list (`registry/ws-00.yaml`, `phase_4_list`) | Done |
| Part B's rules and data, tests first; WS-02 in `CLOSED` | Done, `16bd64e` to `5436987` |
| Rulings F and G, the two checks, and all four run again | Done, 26 Dec 2026. The average check found the eight names above |
| Rulings E, I, K and M in the code; the comparison and the four checks run again, all passing | Done, 26 Dec 2026, `5cd34e5` |
| The table in use; ruling L; issues 9 to 11, 13 and 14; report 02c; the baseline; this hand-over made shorter | Not done: the next session's list, at the top of this section |
| The search of the branch's commits for what `RULES.md` keeps out | Done up to the commit that holds this line, over every line the branch's commits add and their messages: none. To be done again after the last commit |
| The log and the changelog on these rulings | Written up to the stop |
| Anything pushed | No |

### What the files do not say

*Written before rulings 1, 2, 3 and 7 were carried out. Their four parts are history now; "Part B" at the end still holds.*

**Ruling 1, the filing lists**
- **The 532 and 630 pages in report 02c are in no result file.** They came from one command typed by hand: the pages (`filings.files` in SEC's list) not in
  `raw/edgar_phase1/submissions_older` that reach into a member month's days, from the count's day to the as-of day for (a), and from 365 days before the count's day for (b). For 24
  months it is 730 days. **That count was never made**, so nobody knows that it is under 900. The dry run should count with the function that fetches.
- Phase 1's fetch of older pages is the pattern: `company_numbers_2016.py`, `earlier_numbers.py`, `predecessors.py` in `workstreams/phase-1/`.
- **The rule catches exactly 39 of the 44 today, so there is no slack.** The five it misses: Leidos (LDOS), 31 Aug, 30 Sep and 31 Oct 2016, whose page is missing; and Pinnacle (PNFP), 30 Jan and
  27 Feb 2026, which stand under the old company number (0001115055), where no S-4 was seen. A likely reason, not checked: the S-4 was filed by the new one (0002082866).
- It blanks 466 of 88,046 member months in the test window today: 0.53%.
- **Measure it again on the old table, before a new one takes its name.** `market_caps_deals.py` reads `universe_<index>.parquet`, and stops unless it finds the review's 85 and 85 jumps there.
- **`market_caps_deals.json` cannot simply be renamed**: `tests/research/test_report_02c.py` reads it, so the hook refuses that commit. Write the second measurement under another name. The same holds for
  `market_caps_ic_bound_uaa.json` and ruling 7.
- As measured, the rule covers every market cap, the names on a quarter's average and Berkshire and Visa too; an average's day is the last day of its quarter. A deal is read under the month's own company number alone.
- The part of the script called "shown old" is not to be used: for Everest, Citrix, Eastman and Boeing the engine's tag looks like shares issued, not outstanding. The same can make a "wrong" of a right month.

**Ruling 2, Under Armour**
- The filings: 8-K of 28 Nov 2016, 0001336917-16-000116, `november282016form8-k.htm`; 10-K of 23 Feb 2017, 0001336917-17-000017, `ua-20161231x10k.htm`.
- **The cut of 8 Apr 2016 is today a join between two files.** With class A's closes on both sides that day falls inside one file (the one asked as UA), so the cut has to be written again or it is lost. Two ways, neither
  tried: three rows for the key in `price_pieces.csv` (the earlier file to 7 Apr, "not one for one"; the earlier file from 8 Apr to 6 Dec, "shown by a filing"; the first file from 7 Dec), or a row "no return across" in
  `split_list_fixes.csv`. The second has a trap: a row whose `count_scaling` is "none" is refused where the price file lists no event that day (`split_lists.for_share_counts`).
- `market_caps_returns.json` holds the right return of each of the 32 holds, to check the change against (`class_a` in `market_caps_returns.py` builds them).
- **It moves more columns than the market cap's.** For the 8 as-of days from 29 Apr to 30 Nov 2016 the table's `close`, and most likely `adv_dollar`, are read from those bars. Part B's words say that no column changes but those of the
  market cap: this is an exception to bring, or to show apart.
- **The control table is a stored file** (`panels/phase1/control_table.parquet`): UAA's momentum in it was made on the old closes, and it will no longer be what today's code would give.

**Ruling 3, Carnival (CCL, 0000815097)**
- The filings: 10-Q of 27 Mar 2026, 0000815097-26-000037, `ccl-20260228.htm`; 8-K of 7 May 2026, 0001104659-26-057200, `tm2613680d1_8k.htm`; 10-Q of 26 Jun 2026, 0000815097-26-000096, `ccl-20260531.htm`.
- **`share_class_rulings.csv` gives a key one ruling for all its months.** "The average until a day, and the cover count after" needs a ruling with a day in it, which the reader (`share_classes.read_rulings`) does not have.

**Ruling 7, the bound**
- The file's own stamp is misleading: it names commit `a449a44` and "no uncommitted changes", because the stamp looks at the lab and the engine and not at the workstreams' scripts. The option `UAA` came in with `16ee32e`.
- The script writes to one fixed name, so a second run needs another, or the first file renamed together with the test's line.

**Part B**
- **A new table changes the hash** in `phase_2/results/feature_tables.json` (made by `feature_tables_record.py`), which holds the sectors and SIC codes too: one file gives all three.
- The ruling on issue 2 by itself covers the four months of the two missing reverse splits (Arconic 3, CalAtlantic 1).
- **Whether anything reaches the baseline was not checked.** What to look at: the baseline reads the existing score, whose valuation does not read this table; but it shares `market_cap.split_scaling` and the price door, and UAA was a member in
  its years. Ruling 2 leaves UAA's closes from 7 Dec 2016 as they are.
- Times on this PC: the hook 191 to 221 seconds with nothing beside it; `market_caps_deals.py` 2 min 16 s; the other three scripts 16 to 63 seconds. No process of this session is left running.

**For the starter of the next session**: read `RULES.md`, this section, report 02c and the last entry of `LOG.md`; fetch, and work on this branch in this worktree; do rulings 1, 2, 3, 5, 6 and 7, then part B, in the words above.

## The filed figures: what was decided and what came out

**In one line**: rules 14 to 19 are in the tables of 24 Dec 2026, 7:32pm NZ; every check and the baseline
pass; no item loses over 5% of its figures or of its years before; the branch is on `main` since 24 Dec 2026.

**The tables and the code go together.** The files in the data folder are the new ones, and a branch
that has not merged this one holds the old record: the lab refuses it the tables by their hash. The
old files are beside them as `_run3`.

Where things are: worktree `.claude/worktrees/filed-figures-review`. The review is
`research/reviews/filed_figures_review.md`, and its files are not edited. The rules in words are
`research/plans/filed-figures-design.md`, rules 14 to 19, and `filed-figures-items.md`, Sections 7 and 8.
The results, by item, are `research/reports/02b-filed-figures.md`, Section 7.

### The decisions, word for word

**On the review of the filed figures** (the owner, 24 Dec 2026):

> Work in the existing worktree of branch lead/filed-figures-review; its session is finished. Leave
> WS-02's branch alone. Write neutrally, with no names. No data is pulled, no entry is run and no new
> return is read. The review's own files are not edited.
>
> Decisions on the review. Tests first, each seen to fail, with a control beside it. Commit each rule
> before its data is read.
>
> 1. Issue 4. may_be_zero is given only for items where a company can truly have none: buybacks,
>    dividends_paid, shares_sold, debt_raised, debt_repaid, the debt items, short_term_investments,
>    minority_interest, preferred_stock, goodwill, inventory and research_and_development. For every other
>    item it is False. And where all the debt items are blank but an interest cost above zero was filed in
>    the same twelve months, none of them may be zero.
> 2. Issue 3. The figure a year before is blank where that period was filed again, by the view's day, at a
>    value over 10% from the first, measured as rule 10 measures it. It holds for balances and for twelve
>    months. A later filing never blanks an earlier day.
> 3. Issue 1. SKYD and ARRS get their own company's filings where they are on disk. JCI, CB, KNX and AVGO
>    are blank in the months listed, and JCI's market cap is blank there in market_caps too. The universe
>    table and the controls are not changed: a known limit. No pull is made.
> 4. Issue 2: right_company becomes one of the tables' standing checks, and the plant of another company
>    must now be caught. Issue 8: check 1 compares the figure a year before. Issue 6: the code stands, and
>    the words are corrected. Issue 10: DISCK is a known limit, since it has no price file. Issues 5, 7, 9,
>    11 and 12: the words, as the review asks. All eight points of Section 5 go in the skill.
> 5. Before you rename or remake any table, STOP and ask me whether the check of WS-02 has finished. It
>    reads the same files.
> 6. Then remake the tables, run every check and the baseline, and the review's own reader with these rules
>    added in a new file. Give, by item, how many member months each decision blanks. Bring me any item that
>    loses over 5% of its member months, any check that fails, and nothing smaller.
> 7. For the records: add to RULES.md the rule WS-02's hand-over gives word for word on yearly definitions,
>    and that NOA and INVCH are WS-02's and not WS-07's.
>
> Update report 02b, the design, the skill, the hand-over and the log. The hand-over says what WS-02 does
> next: merge main, run features_match, names_with_four and enough_values again with the earlier files
> renamed, and change no registered word. Commit, then give me the push command and the pull request's title
> and description. Stop.

**The four additions, on the check of WS-02** (the owner, later that day):

> Not A yet: there is more to build before the tables are remade. Commit the control's result first.
>
> The check of WS-02 has finished. Its report is research/reviews/ws_02/pre_run_check.md on branch
> research/ws-02-quality at 37e7b80, with zero_readings.py beside it. Read them with git show, and leave that
> branch as it is. No session is reading the tables.
>
> Your three readings stand. The merger cases the year-before rule can't catch are a known limit: give their
> count and name the ones known.
>
> Four additions, on the same terms: tests first, and each rule or list committed before its data is counted.
>
> 1. Its issue 1, by its second way. A figure other than zero filed under another tag for the same line leaves
>    the mark, so the blank may not be zero. Use the check's lists of tags, totals of debt included. Do the
>    same for every other item on the list of items that may be zero, so that the tables are remade once:
>    search SEC's facts by plain words, settle each tag by its meaning, and commit the lists.
> 2. AvailableForSaleSecuritiesCurrent may be read as a figure of short_term_investments, as its last tag, if
>    it passes a test: where it and MarketableSecuritiesCurrent are filed for the same day, they differ by over
>    1% in no more than 10% of cases, over at least 30 companies. If it fails, or there are too few, it only
>    leaves the mark.
> 3. Its issue 2. For a balance, the mark also counts a figure other than zero for a day up to 374 days before,
>    so that last year's balance is seen. A 52-week year and a calendar year are then treated alike.
> 4. The interest-cost rule already decided stays, since no list of tags is complete.
>
> The rule that brings me an item losing over 5% of its member months is about figures. For zeros held back,
> give the count by item and index, and bring me nothing for its size alone. In the hand-over, WS-02's next steps
> also include running the check's own comparison again on the new tables.
>
> Once these are built and committed, you have my yes: rename the old files, remake the tables, and finish as you
> were told. You need not ask again.

**The lead's three readings, which stand**:

1. **Twelve months added up from three filings.** On each day a piece is filed again, the total is added up again
   from the newest filing of every piece and held to the total first made. One piece moving over 10% is not
   enough by itself. A figure made from two others is held in the same way.
2. **Share counts are left out of the year-before rule.** The decision names balances and twelve months, and a
   count filed again is most often a split, which the lab puts in itself. How many it would have blanked is counted
   (check 1, `share count filed again`).
3. **ARRS is blank for its one month.** Its own company's filing list is on disk and its facts file is not.

**While the tables were made and checked** (the owner, that evening):

- The tags added to the check's own lists stand. The hook's 311 seconds is noted, and nothing is done about it now.
- On check 6's one case, ARRS: "Record it as read. I add this one case with its filing, rerun check 6, then carry on in
  order".
- On check 1's one figure, Papa John's:

> A: record the Papa John's figure as read for checks 1 and 7, test first, run check 1 again and carry on. Write the point
> into rule 15: of two filings on one day, the one SEC accepted later is the newest.
>
> For the checks still to come, you need not stop for a case like this if all of these hold:
> - the lab does what the written rule says, or the words leave a gap and the lab's reading is the natural one;
> - the filing that shows it is on disk and is named;
> - it is a single figure or a single name, not a kind of case that comes back;
> - all such cases together touch no more than 10 member months.
>
> Record each one by itself, never by loosening a check, and list them all in your final message.
>
> Stop and bring it to me for anything else: a wrong figure in the tables, anything known too early, the same cause in more
> than one company, or an item that loses over 5%.

### What came out

All in `research/workstreams/phase_2/results/`. The commits: `4a158e6` to `9bc2092` the rules and their build; `4aa7e50` the
count and the skill's words; `4df5ab2` the renames; `dfa9591` the tables; `950fd58` and `763f2f4` the two cases read; `cc5144c`
checks 1 and 5 and the baseline; and the commit that holds this hand-over, with check 7, the count and the words.

| Check | Result | File |
|---|---|---|
| 1, a second way | Passes: 3,654,120 compared, 3 read one by one, none unexplained | `filed_check_two_ways.json` |
| 2, `one.pit` | Passes: 224,034 compared, none unexplained | `filed_check_engine.json` |
| 3, the filings | The same as each time before | `filed_check_filings.json` |
| 4, no lookahead | Passes: 20,205,293 rows, none different | `filed_check_no_lookahead.json` |
| 5, the extremes | The same ten as before, each right as filed or a known limit | `filed_check_extremes.json` |
| 6, whose filings | Passes: 0 unread, 18 of 18 as ruled, the plant seen in 8 of 8 | `filed_check_right_company.json` |
| 7, the second reader | Passes: 4,773,880 cells, 3 differ, all read one by one | `filed_second_compare.json` |
| The baseline | Passes its rule: 2,904 of 2,905 equal | `review_24_dec_compare.json` |
| What each decision takes | The most is 2.24%, income tax's year before in the S&P 500; nothing not put down to a decision | `filed_decisions_count.json` |

**Read one by one and let through: two cases, 4 member months.** ARRS on 31 Dec 2015 (check 6) and Papa John's operating income a
year before, May to July 2020 (checks 1 and 7). Report 02b, Section 7, has each with its filing.

### If the tables are ever made again

- Rename the files first, and commit the renames; every script refuses to write over one. Checks 2, 3 and 4 run side by side
  (3 min 40 s); 6 takes 1 min 45 s; 1, 5 and 7 each run alone, with nothing beside them (7, 6 and 12 minutes: this PC has 15 GB).
  The baseline runs from a fresh worktree at the commit, as its own text says.
- **The second reader's author must stay blind.** Its worth is that whoever writes it has not opened the lab's code for the rules.
  Extend it with a helper told so, and tell it which files are barred: `filed_figures.py`, `features/filed.py`, `feature_tables.py`,
  the scripts of `phase_2/`, the lab's tests of them and the skill. `filed_other_tags.py` holds names alone and may be read.
- **This worktree holds data that git does not.** `research/data/reviews/filed_figures/` and `filed_ruled/` are what the helper handed
  on the old tables and on the new ones. The count can only be made again with both. Do not remove or clean the worktree without the
  owner's word.

**GATE 1 PASSED on 22 Dec 2026.** His words (registry `phase-1.yaml`,
`gate_1`):

> Gate 1 passes. The Factor Lab gives back the stored validation and the Phase
> 0 baseline, and refuses the lookahead, the lockbox and a second run. P1-G7
> failed and stays failed on the record; the noise bar, checked by G8, G9 and
> G10, is its remedy. The site's score is not shown to predict returns in
> either period. The known limits stand as listed. Section 6 is frozen. Phase 2
> starts with one workstream, WS-06, alone: no second one starts until its
> first entry has run on both indexes and I have seen it.

**WS-06 is closed** (24 Dec 2026). Its 13 price signals each ran once in both
indexes and none is shown. Its findings report, `research/findings/ws_06.md`, its
review, `research/reviews/ws_06_review.md`, and all its files are on `main`.
**"Not shown" is a weak word there.** From each entry's own spread, months and bars,
at a true IC of 0.03 the five Tier A entries clear theirs 14% to 36% of the time and
the eight Tier B entries 4% to 16%; at 0.05 it is 35% to 81% and 17% to 69% (the
review, issue 1; the program's middle figures are in
`research/reports/02a-what-the-bars-miss.md`).

**WS-02, quality, is closed** (25 Dec 2026). Its seven signals and their combination each ran
once in both indexes, and none is shown. Its section is the last one here. **No next workstream
is named yet**: each starts on the owner's word.

Phase 1 is one commit on `main`. The commits of Phase 1 that the records name
by their short hash are on the lead's PC only, under a local tag that is never
pushed: do not look for them. From Phase 2 on, every commit is on `main`.

## Where you start

1. Your prompt is `research/PROGRAM.md` Section 11.2, with your number and
   name filled in. It lists what you read. Read it in parts, by heading.
2. Your worktree and branch, from the main folder, off GitHub's `main`:

   ```
   git fetch origin
   git worktree add .claude/worktrees/ws-XX-<name> -b research/ws-XX-<name> origin/main --no-track
   ```

3. **The data is in the main folder only.** Your worktree has the manifests
   and no data. In every shell that runs a lab script, set
   `RESEARCH_DATA_ROOT` to the main folder's `research/data`. A missing folder
   or file is an error, never an empty answer.
4. The libraries: `requirements.txt`, `requirements-dev.txt` and
   `research/requirements.txt`.
5. Your folders do not exist yet; you make them. They are the ones Section 9
   lists: `research/lab/features/ws_XX/`, `research/workstreams/ws_XX/`,
   `research/registry/ws_XX.yaml`, `research/findings/ws_XX.md`,
   `tests/research/ws_XX/`, and a request in `research/requests/`. Write
   nowhere else. Do not push: when a piece of work is finished and the lead
   has checked it, the owner pushes the branch, opens its pull request and merges
   it with a merge commit. Every commit on your branch becomes public that
   way (`RULES.md`, "Where the work happens", says what none may hold).
6. At most two workstream sessions run at once, and each starts on the owner's
   word.

## What you start from

- **Not a score that works.** The site's score is "not shown in 2016-2021" in
  both indexes (`WS00-H2016`), and on 2021 to 2026 it points the right way
  but does not clear its bar (S&P 500 +0.0275, t 1.81; S&P 400 +0.0203, t
  1.49). No factor is promoted. "Already-promoted features" is none.
- **A tool that is hard to fool.** One call evaluates one feature, with every
  metric of Section 6.2, from its registry entry or not at all.
- **The months.** January 2016 to May 2024: 70 months of discovery and 31 of
  validation in each index. The lockbox, June 2024 on, is refused.
- **The literature report** of your area, `research/literature/ws-XX-*.md`,
  and `methods.md`.
- **The program's count of tests stands at 62**: 41 of WS-00's, WS-06's 13 and
  WS-02's 8. Each entry you register adds to it, the failures included.

**`WS00-H2016` has run: no re-run and no variation of any kind.** The S&P
400's sector-neutral figure (t -2.06) gets no follow-up. `P1-KNOWN-NULL`, `-2`,
`-3` and `-4` are not run again. No gate is run again. SPY's closes, the Kenneth
French factors and State Street's file are downloaded: nothing of them is
pulled again.

## How a new feature is run

The order of work is the `evaluate-factor` skill
(`.claude/skills/evaluate-factor/SKILL.md`). In short:

1. **Register and commit** the entry in `research/registry/ws_XX.yaml`:
   definition, prior evidence, predicted sign (always +1: a higher value is
   the one predicted to do better), tier, noise seed in your range, status
   "pre-registered". The harness refuses an entry whose tier, sign or seed was
   changed after its first commit. A batch may be registered in one commit and
   its features built in one or a few; the entries are then run one at a time.
   **In that same commit goes `WSXX-ALL`, the combination of them all**, and before
   the first entry runs a script shows that each gives enough values (the skill,
   "The combination entry"; the steps in order are in WS-02's section, below).
2. **Build the feature, test first.** It reads only the view it is handed, cut
   off at its day. The skill has one table of everything that is, and is not.
   SIC codes, SPY's closes, company numbers by the day each became public, and
   market caps are ready made and need no request. Other new data comes in as a table with a "date" column, the day it became public,
   read through `view.table`.
3. **Run the S&P 500, commit its files, then run the S&P 400, commit its
   files.** The run's settings come from
   `research.lab.run_settings.for_index(index)` and are handed on unchanged.
   The first reading in a process takes about 14 seconds.
4. **The harness writes the files itself**, into your `results/` folder: a
   record before the first return is read
   (`<ENTRY-ID>_<index>_record1.json`), then the noise features' t values
   (`<ENTRY-ID>_<index>_noise1.json`, about 230 KB), then the report
   (`<ENTRY-ID>_<index>.json` and `.md`). Commit all four.
5. **A run counts from its record.** One that stops partway has been used:
   commit its record and tell the lead. A second run is refused.
6. **Record the result in the entry in the report's own words, in quotes**
   (the S&P 400's clause holds a colon).

**A worked example**: WS06-REV1M, run on 23 Dec 2026 by the skill to the letter.
Its entry is in `registry/ws_06.yaml`, its feature
`research/lab/features/ws_06/rev1m.py`, its run script
`research/workstreams/ws_06/rev1m_run.py`, its test
`tests/research/ws_06/test_rev1m.py`, and its six files in
`research/workstreams/ws_06/results/`. Its runs took about 6 and a half minutes
in the S&P 500 and 5 and a half in the S&P 400.

What stops you, and what to do:

| What the harness says | What it means |
|---|---|
| The working copy is not clean | Commit the last run's files. Never delete, stash or clean them |
| `TooFewValues` | No month has 20 names with a value and two different values among them. No run was used |
| "Not the lab's own: ..." | A setting was changed by hand. Hand on what `for_index` makes |
| "no headline t" in the report | The report is whole. The reason is in `no_headline_t`; the FDR step's p is 1 |
| `Lookahead` | The feature asked for something dated after its day. An error to fix, never to catch |
| A name refused for any reason but "no price file" | The run stops. Bring it to the lead |
| `Locked` | The lockbox, or a freeze passed by hand. Do not work around it |
| A report stamped "suspect" (a mean IC of 0.10 or more) | Treat it as a bug. Commit the files, write "suspect: with the lead", and STOP. The other index is not run until the owner rules |

**How the lead's word reaches you** (a run again, a stamp cleared): the lead
writes a dated line in `phase-1.yaml` to `phase-4.yaml`, it reaches `main` by
pull request, and you merge `main` into your branch. After a stamp is cleared the entry goes back to
"pre-registered" with the result "not run in the sp400; the sp500 run, stamped
and cleared".

**Data you do not have**: you do not pull. Write a request in
`research/requests/` (its README says how) and tell the owner.

**The hook is the check.** It runs in your worktree at each commit and refuses
the commit on a failure. Since 23 Dec 2026 a commit of nothing but run files,
recorded results or notes runs a short set, in about 40 seconds, with your findings
report's own tests once you have them (`tests/research/ws_XX/test_findings.py`). **Since 25 Dec
2026 a red team's result files are run files too**: a `.json` or `.md` added to
`research/reviews/ws_XX/results/`. Any code there runs everything, and so does a result file that is
changed, renamed or deleted, in either folder. Any code
change runs every research test, and so does the commit that holds a hand-over,
your session's last. "Every" leaves out the closed WS-06's tests where nothing they
read has changed. The hook says which it ran, and why. Everything takes three and a half to a little over
four minutes since 25 Dec 2026, WS-02's tests in it and one session working: 211 seconds at `8192cfd`, 225 when it
was timed, 250 at `81a9721`, each 4,308 passed, 3 skipped. The line is five minutes
with one session and seven with two; a time over it goes in your log, and you tell the
lead. Run nothing of your own beside a commit.

## The scans that read your code

They read source only, at every commit (`tests/research/test_lab_rule_scan.py`
and `test_lab_script_scan.py`), and they over-count on purpose. A false alarm
is never an exemption: rename your code, or bring it to the lead. They fail:

- a feature module that opens a file, or reaches the lab by any way but
  `research.lab.features`;
- a feature that reaches behind the view;
- a result written any way but `research.lab.results.write_new`;
- a script with neither the scratch start nor `pull.no_network()`, a dry run
  that could reach the network, or one that asks the engine for bars outside
  `no_network()`;
- a setting passed by hand;
- any file under `research/workstreams/` that names the freeze.

Run a script from your worktree's top as a module: `python -m
research.workstreams.ws_XX.<script>`.

## Known limits that stand

If your result leans on one of these, say so in your findings report, under
"Data". The longer list is report 01, Section 7.

**The data**

- A sector is today's label applied to the past (registry WS00-L1). The
  controls are scored on it, and they stand (his word, 14 Dec).
- **The industry codes' dates.** A SIC code is today's too, applied to the past: no
  free dated source was found, so how many names changed industry in the window is not
  known, and ten codes against EDGAR were not checked (project decision, 24 Dec 2026).
- The incremental row is measured on the names that have all four controls:
  about seven name-months in ten in the S&P 500 (99 of the 101 months), three
  in four in the S&P 400. Each report prints both counts.
- **The four controls keep the skipped quarter.** The engine's "twelve months"
  misses the fourth quarter on about 84% of name-dates. So a value or quality
  entry can look new only because it repairs that flaw. Every findings report on
  one says so beside its incremental row, as well as under "Data".
- Six S&P 500 names have no price file: GOOG, NWS, FOX, DISCK, UA and ACE. A
  report lists them as refused for "no price file".
- Before January 2021 the check that a ticker's prices are one company's is
  weaker (Section 6.5).
- **The lab's LIST of dividend events is matched by symbol.** It lacks what a
  renamed company paid under its earlier ticker; for BNY, COR, DOC and CADE it
  holds another company's rows, and it still holds what Alpaca gives for
  MAC's day. Nothing the harness reads uses it. A dividend feature must not,
  for these keys.
- Alpaca's dividend list misses some special dividends, and the adjusted
  series follows it (Cracker Barrel 2016 to 2019; Ford in early 2016).
- CADE's own dividend of 14 December 2021 (0.20 a share, 0.69% of the close)
  is not in the series.
- The rule for a dividend listed at another amount than the filing's is used
  for one day only (MAC's, 21 April 2020).
- BFH's 12 S&P 400 rows whose momentum looks back over 8 November 2021 are not
  re-scored in the baseline measurement.
- The Kenneth French Data Library revises past values. An exposure in a report
  is to the factors as downloaded on 8 December 2026 NZ (CRSP vintage 202609).
  The files end on 30 September 2026: a lockbox run whose holds run past that
  is refused until a newer download, a new named pull.
- SPY, 20 March 2026: Alpaca's series takes out 1.8226 a unit where State
  Street's record says 1.796999 (2.56 cents, 0.003875% of the price). His
  ruling. SPY's distribution of 18 December 2015 is before the first bar (4
  January 2016), so no hold spans it.
- SunPower, 18 November 2026, "not settled" in `split_list_rulings.csv`: a
  known limit, settled only if it ever touches a member month.
- Visa's ruling cell in `share_class_rulings.csv` keeps its old words, with a
  dated note that the code uses the company's own as-converted total.
- **The filed figures** (the owner, 24 Dec 2026; sizes in report 02b, Sections 5, 6 and 7):
  - a figure a year before can be another business's after a merger in which the other side counts as the
    buyer. For the five names known (JCI, KNX, CHFC, HR, COLB) it still stands in 47 of 57 member months;
    CBS and Viacom in 2020 is a milder form. An entry on a change over a year gives the coverage of `before`;
  - `may_be_zero` rests on lists of tags that are not complete: a line filed under a tag outside them can
    still be read as zero. Tags that fewer than five companies filed were not read;
  - JCI, CB, KNX, AVGO and ARRS are blank in 15 member months of 2015 to 2017, where the right company's
    facts are not on disk. The universe table and the controls keep the company they had there;
  - DISCK has no filings and no price file;
  - an item is what the company tagged, not a definition;
  - a report can give a figure a thousand or a million times too large or too small, and
    nothing blanks it: 0.16% of member months at most in any item, where it can be shown.
    An entry that uses a change in the filed share count says in its registered definition
    what size of change it treats as blank;
  - a new holding company's own small balance sheet is handed over until its first report
    after a merger (WestRock, Amcor, Linde);
  - a wrong sign stays in a line that can be below zero (debt due in a year, depreciation);
  - twelve months put together from pieces are held to a second version of their earlier
    part, and often there is none: for up to 3.5% of member months (debt_raised, S&P 500).
    Nor is the year held to its own parts;
  - transition reports (10-KT, 10-QT) are not read: 0.1% of member months or less (the market caps' share counts do read them);
  - gross profit is thinner in 2016 to 2018. An entry that uses it gives its coverage by
    year;
  - a bank's revenue is before its interest cost. An entry that uses revenue says what it
    does with banks.
- **The market caps** (the owner, 25 and 26 Dec 2026; the longer list is in `research/lab/README.md`, "Limits of version 1"; report 02c):
  - 76 member months of CPAY, GXO, JBHT, RGA, PCG, PR, AA and CZR are known to be wrong or out of date, 36 in the test window,
    until the seventh build;
  - a cover's count under 10% from its own report's balance sheet is not looked at, and 38,839 member months on a cover
    have no balance sheet count to set beside it;
  - Pinnacle's January and February 2026 stand on a count from before its deal, whose S-4 was not seen;
  - issue 9 of the review: a split's factor is not exact (71 member months, by at most 0.017%);
  - issue 10: a count filed on the as-of day is used even if it came after the close (1,210 member months);
  - issue 11: a cover's count can be copied from a year before (Cardinal Health, one quarter, 1% to 2%), which one source
    cannot show.

**What the lab cannot see** (his ruling 1 of 20 Dec: "What takes a deliberate
trick is a known limit; the red team and the lockbox hold against that")

- Of report 01c: 1.4 and 2.3 (apart from 2d), 1.5 (apart from 2j), 1.9, 1.10,
  1.11, 1.13, and a module's setting assigned by hand.
- Four that each need a deliberate act: a run's record deleted before any
  commit together with its report; git's reflog expired or a run's commit
  removed from it; a report edited by hand before it is first committed; a
  report written by hand and committed with fields that match its entry.
- The look-ahead alarm does not see a small leak (an IC of 0.03, say).

**Phase 1's own scripts**

- A gate script run again stops partway and can write no record. No code
  refuses it as a whole; gates are never run again.
- Scripts that ran once, are records, and would now be refused:
  `run_settings_check.py`, `fresh_worktree_check.py`, the three known-null run
  scripts, `audit2/part1_b_runs.py`, and the delta check's probes of 1.2, 1.3,
  2.1 and 2.2 (F03, R13, D13, T13, D12, D10, W10 and V14 among them). The
  reports of `P1-KNOWN-NULL` and `-2` were named before the one-report rule.
- P1-C1 would not pass on today's door, by design of the fixes of 8 to 12 Dec.
  A comparison of your figure with Phase 0's panels differs on those names.
- The 808 rows of 7 Dec in the scratch database's cache table stay (P1-C3).
  The lab's door does not read them.
- `WS00-H2016`'s entry reads differently from the commit that first added it
  (its `predicted_sign` words moved to `ws-00-archive.yaml` on 11 Dec).
  `registered` refuses it first for its status.

## Things that bit Phase 1

- **"Refused" proves nothing unless a control gets through.** Test the honest
  version beside the one that must be refused.
- **A test that matches one common word cannot fail.** Match the refusal's own
  part, then take the rule out in a scratch process and see the test fail.
- **A figure goes into a file after the run that gives it, copied from its
  output.** Slips on 8 Dec and again on 22 Dec 2026.
- **YAML reads a leading zero as octal**, and a result with a second colon
  outside quotes breaks the whole file.
- **A commit command that shows only its last lines hides the hook's line.**
  Search the output for "passed".
- **A shell that moves into a folder stays there.** Start each command from
  your worktree's top.
- **`WinError 1450` at collection means the PC ran short of memory**, not that
  a test is broken (`RULES.md`).
- **When a test fails, write down its name before running anything again.**
- **A subagent's hand-back is a claim, not a finding.** Check it before use.
- **Files are changed with the file tools only**: no shell here-documents and
  no `sed -i`.

## For the lead

### The lead's open list

**First, before any workstream: the returns, in a session of their own** (the owner, 25 Dec 2026, ruling 4 on the market caps, word for word in "The rulings on part A", above): DWDP, the ten
candidates (YUM, CTXS, PNR, ASH, SNX, XPO, ZD, VYX, ENOV, WYN), KAR and TNL. Its three points are there, and ruling 5 holds for it. What that session should know:
- **DD's row cannot be copied to DWDP as it is.** DD's two events of 3 June 2019 are one row of `split_list_fixes.csv`, made on a listed factor of 0.4725. DWDP's price file lists nothing that day, so the door would refuse it: the
  row needs an empty `list_factor`. The engine's factor for Corteva is filed under the key DD alone in the result of the first closes.
- **Other keys of one company**: `market_caps_returns_more.json`, part 6, found three pairs whose adjusted series part on some day: DD and DWDP; EHC and HLS (1 Jul 2022); CHRD and OAS (18 Mar, 31 May and 1 Jul 2022). The last two were not looked at.
  It compares only keys that share 20 days of bars.
- **The 10 calls** are the 8-Ks of YUM, CTXS, PNR, ASH, SNX, XPO, ZD, VYX, KAR and TNL. The accession of each is in part 7 of that file. WYN's is TNL's, the same company; ENOV's is on disk (`filings_read`).
- That file's 43 days hold real moves too, and nobody has read them one by one. IFF, 1 Feb 2021 (x 1.16), is one to read.
- From general knowledge, in no filing read here: Citrix's was a business handed out and merged the same day into LogMeIn, which is the lab's key LOGM and already traded.

- **The control table is made once by that session, after its last fix, and no entry runs before then** (the owner, 25 Dec 2026, ruling C).
  `panels/phase1/control_table.parquet` still holds the momentum of UAA made on its old closes.

Then what WS-02's close left (25 Dec 2026). None of them holds up its pull request.

1. **The watchlist's one written rule**, put to every entry of every workstream. It is not
   written. It is due before the end of the program, and nothing is put on the watchlist before it.
2. **WS02-DGPA's "yes" is read together with its side.** In the S&P 400 its report says
   `clears_both_at_5_percent: true`, and that is on the side that was not predicted (mean rank IC
   -0.0230, t -2.32). The field is the size of the t alone. Whatever reads the reports, for the FDR step
   or for Phase 3, reads `on_the_predicted_side` with it. A dated note beside the entry says so.
3. **The hashes of the lab's tables, written into each result made from them.** The tables are
   not in git, so a result that names only its commit does not say which tables it was made on (the
   review of WS-02, issue 9: `features_match_*.json` and `enough_values_*.json`).
4. **WS-02 is in `CLOSED`** (`research/lab/hook_set.py`) since 25 Dec 2026. Its tests import a file of WS-06's and
   two of `phase_2`'s, so a change there runs them too (`READS_TOO`).

### Standing notes

**Before the next harness check is run**, the registry check is made to open its
reports (the owner, 23 Dec 2026). A test in `tests/research/test_lab_registry.py`
fails when one is registered, and says what to build.

**The hook** is `research/lab/pre-commit.sh`, copied as `git show` gives it to
the main folder's `.git/hooks/pre-commit`; the one before it is beside it, as
`pre-commit.before-24-dec-2026`. A change to the file is not in force until it
is copied again, on the owner's word. The change of 24 Dec 2026, in the comment alone, was
copied that day at 12:34pm NZ. Which tests are run is `research/lab/hook_set.py`, which the hook
reads from the branch it runs in. A workstream that closes is added to `CLOSED` there.

**Its time, before and after 25 Dec 2026** (`phase_2/results/hook_times_*.json`; no other test run was on the PC):

| Run | Tests | Seconds | Seconds of work, over four workers |
|---|---|---|---|
| Before, three runs | 3,712 | 308.5, 277.5, 295.7 | 1,051, 1,009, 896 |
| After, two runs, turn about with the last two | 3,759 | 217.9, 195.6 | 725, 648 |
| After, with WS-02's tests in it, one run | 4,311 | 227.2 | 774 |

- **Nothing was measured with two sessions working.** The work is 28% less, so those runs should fall in step, and nobody has seen it.
- **The PC's own speed moves the times.** Under a long load its processor slowed from over twice its base speed to about 80% of it,
  and files nobody had changed took up to 70% longer (read off the screen that day, in no result file). Compare two commits turn about, never one now and one an hour ago.
- **Where the time goes now** (774 seconds of work): 25% `test_lab_harness_registry.py`, 17% WS-02's tests, 13%
  `test_lab_registry.py`, 5% `test_lab_registry_combination.py`, 3% WS-06's.
- **What is left is mostly git.** The registry check asks git four questions for each report. One test, the check of the program's
  own registry, takes 16 seconds with 42 reports, is in the short set too, and grows with every workstream. If the time comes back,
  asking git once for a file's reports is the place to start.
- To time it again: `python -m research.workstreams.phase_2.hook_times <name>`, with nothing beside it.

**How the tests share what they set up** (25 Dec 2026). A made-up run that many tests read is made once in a process
(`_the_run`, `test_lab_harness_registry.py`), a small repository once (`tests/research/kept.py`), a made-up name of WS-06's once
(`ws_06/made_up.py`). Each test gets a copy of its own. **A test that changes the lab, or the registry first, makes its own run
with `harness.evaluate`**; `_the_run` refuses it. That the tests still catch what they are for was shown with 79 planted faults
(`phase_2/hook_faults.py`, `results/hook_faults_1.json` and `_2.json`).

**When the lab's code changes**, the baseline is run and compared the same way:
`research/workstreams/phase_2/baseline_names_rerun.py` and
`baseline_names_compare.py` are the pattern: its rule names the pin's fields, and
it passed on 23 Dec 2026. The baseline does not call the harness. For a change to
`engine/`, the pattern is `baseline_engine_words_rerun.py` and its compare.

**The latest baseline is `faster_hook_...`**, on today's pin, at `ffde464`
(`baseline_faster_hook_rerun.py` and its compare; 45 seconds). Hold the next one to it.

**An unfinished merge** (the owner, 25 Dec 2026: "the registry check must not read an unfinished merge as a finished one").
Merge `main` in one step, whatever conflicts: the way round of 24 Dec 2026, in two steps, is not needed any more. When a merge stops at
a conflict the hook runs before the merge is a commit, and `HEAD` has nothing of what the merge brings. So where `HEAD` does not
hold a thing, the check now asks the commit being merged in:
- a report counts as committed where it is staged, and on disk, exactly as that commit has it. One changed on the way, staged or
  not, is refused, and so is one the other branch changed after it was added;
- a combination entry is held to its first commit there. Until then a bad one a merge brought was let through without a word;
- a lead's clearance a merge brings is read, by the check alone. A run still refuses it, and still needs a clean working copy.

Met for real that day: with WS-02 being merged in, the old check found 16 problems, one for each of its reports, and the new one
none. **A merge with no conflict runs no test on this PC**: git does
not call the pre-commit hook for it. GitHub's run on the pull request is its check. `git merge --no-commit --no-ff`
and then `git commit` runs the hook on it.

**The pin moved on 23 Dec 2026**, on the owner's word, to `975364f`: only the
engine's comments changed, and the baseline gave the same figures. A branch made
before it is off the pin until it merges `main`; its reports would say so.

**The owner's name** stays in 12 files, 61 times, and no more is to be taken out
(`RULES.md`, "Where the work happens", says which and why).

**A run again** (his choice A, 14 Dec) and **a stamp cleared** (22 Dec) are
blocks in a lead's file. `phase-2.yaml` does not exist yet: make it
with the first of them, on a branch of the lead's own. It reaches `main` by
pull request, which is the owner's to merge.

```
runs_again_20_dec_2026:
  WS06-MOM:
    sp500:
      his_words: "..."
      reason: ...
      earlier_report: research/workstreams/ws_06/results/WS06-MOM_sp500_run1.json
clears_20_dec_2026:
  WS06-MOM:
    sp500:
      his_words: "..."
      reason: ...
      report: research/workstreams/ws_06/results/WS06-MOM_sp500.json
```

Each `runs_again` line allows one more run. The earlier report is renamed
(`_run1`, the `.json` and the `.md`) and committed first. After a run that
stopped partway, the line names its record.

**When a change to `engine/` reaches `main`** (his word, 22 Dec 2026): the lab
is then off its pinned engine, and every report would say so. The lead runs
the 2021-26 baseline and compares it with the saved one, value by value, and
the pin (`research/lab/engine_pin.py`) moves only on the owner's word. No
workstream moves it. The pattern is of 22 Dec, in
`research/workstreams/phase-1/audit2/`: `gate1_baseline_rerun.py` (from a
fresh worktree), `gate1_baseline_compare.py`, and `engine_change_reach.py` with
`engine_change_reach_links.py`, which say whether the lab reaches what changed.
Each writes a new result file and never over an old one.

**At a workstream's merge**: before the owner pushes its branch, check that it
changes nothing outside Section 9's list, `research/lab/` and the lead's
registry files above all, but for its red team's own path
(`research/reviews/ws_XX_review.md` and `research/reviews/ws_XX/`), and that none of its commits or commit messages
holds what `RULES.md` keeps out of them. Then add the lead's own part: one
line in `LOG.md`, and its literature notes moved to `research/literature/`.
It goes on the workstream's branch as the last commit before its pull request,
after the lead has checked that the branch touches only its own paths (his
ruling, 23 Dec). Then give him the push command and the pull request's title
and description.

**The lists**: Phase 4 holds 20 items (`registry/ws-00.yaml`, `phase_4_list`),
Phase 3 holds 4 (`phase_3_list`: the one lockbox run needs a code change
first).

**When the scheduled jobs run, NZ time** (daylight time, UTC+13; on the
24-hour clock). A push to `main` starts none of them and disturbs none under
way.

| Job | When (NZ) |
|---|---|
| Creator scan | every day 01:00, 07:00, 13:00, 19:00 |
| Bots, before the US open | Tue to Sat 01:30 |
| Bots, the daily run | Mon to Fri 10:45 |
| Warm caches | Tue to Sat 10:30 |
| Leaderboards | Sun 02:10 (S&P 400), Mon 02:10 (S&P 500) |
| Snapshot | Mon and Thu 04:30 |
| Validation | the 1st 17:00 and the 2nd 05:00 |

A clear time to push: 14:00 to 18:30 NZ, any day but the 1st of a month.

## Tests

- After `main` was merged into the branch (22 Dec 2026): the whole suite,
  4,341 tests, 4,323 passed, 18 skipped. The skipped: 15 want a Postgres
  address (`TEST_POSTGRES_URL`), 3 want `bash`, which PowerShell lacks. Gate
  1's runs added 17 research tests, so 4,358 are collected.
- **The whole suite runs on six workers, not eight.** On eight, one web page
  test passed its own limit of 30 s.
- The number check of report 01
  (`research/workstreams/phase-1/check_report_numbers.py`): 239 checks, 0
  failed.
- **GitHub runs the whole suite on Linux**, on every pull request and on every
  push to `main` (`.github/workflows/tests.yml`; item 17 of the Phase 4 list,
  built early). It installs the newest versions the requirements files allow,
  so it can fail on a package's new version when nothing here changed (item 19
  is the remedy). This PC's packages are older and are not upgraded without
  the owner's word. The hook on this PC is still the check at each commit.

## What comes next

1. **The market caps**: the rulings of 25 Dec 2026, then part B, on branch `lead/market-caps-review`. WS-02 in
   `CLOSED` is part of it. **Then the returns, in a session of their own, before any workstream.** Then the other three points of "The lead's open list", above. The faster hook's pull request and
   WS-02's are merged (25 Dec 2026).
2. **WS-06 is closed.** The lead's check of its branch and of its findings report is
   made, its pull request is merged, and the list it left for the lead is done (24 Dec
   2026). **The FDR step waits** until the program's entries are all in (project
   decision, 24 Dec 2026). Its reports were written before a blank by-sector row gave
   its reason, and before a run saved its noise t values. They stay as they are.
3. **The combination entry is built** (24 Dec 2026), with the S&P 400 report's first table,
   the noise t values and the hook's choice of tests. All of it is on `main`.
4. **Waiting for the owner's word**: which workstream is next.

## WS-02, quality: closed

**All eight entries are not shown** (25 Dec 2026). Seven signals and their combination, `WS02-ALL`, each ran once in
each index, on the tables of filed figures of 24 Dec 2026. None is promoted and none is on the watchlist. **They bring the
program's count of tests to 62.** The FDR step waits for the whole program.

| Entry | S&P 500: mean rank IC, 21 trading days (t) | S&P 400: mean rank IC |
|---|---|---|
| WS02-GPA, gross profit over assets | -0.0020 (-0.14) | -0.0083 |
| WS02-NOA, low net operating assets | +0.0142 (+1.83) | +0.0040 |
| WS02-INVCH, low growth of inventory | +0.0017 (+0.15) | +0.0049 |
| WS02-PACC, low percent operating accruals | -0.0045 (-0.42) | -0.0031 |
| WS02-ACCR, low balance sheet accruals | -0.0150 (-1.43) | -0.0053 |
| WS02-CFOA, operating cash flow over assets | +0.0178 (+1.44) | +0.0087 |
| WS02-DGPA, a year's rise in gross profit over assets | -0.0136 (-1.23) | -0.0230 |
| WS02-ALL, the combination | +0.0041 (+0.51) | -0.0064 |

- **"Not shown" is not "no effect".** Each entry by itself at 95%, in the S&P 500: a true rank IC of 0.05 is
  outside what the months are consistent with for all eight, and 0.03 for six; the size expected before the runs is
  inside for five and at the edge for three. With all eight read at once it is inside for all.
- **WS02-NOA is the nearest**: it meets every rule judged by a sign and fails the bars (1.98 and 2.25).
- **WS02-DGPA's "yes" in the S&P 400 counts against it**: see "The lead's open list", point 2.

Where things are: the report, `research/findings/ws_02.md`; the review, `research/reviews/ws_02_review.md`, whose ten
issues are each settled where `research/workstreams/ws_02/LOG.md`, part 6, says; the notes on papers,
`research/literature/ws-02-quality.md`, `ws-02-additions.md` and `ws-02-papers-reopened.md`; its own hand-over,
`research/workstreams/ws_02/HANDOFF.md`. **One comment still names the notes' old folder**, at the head of
`registry/ws_02.yaml`: the registry's words are not changed. Read `research/literature/` there.

**No entry is run again, and none is registered because of these results.**

The rest of this section is what WS-02 started from. It is kept for the next workstream that reads the filed figures.

### What a workstream can read of the filed figures

Everything below is ready made and needs no request. The run script asks for
`settings.lab_tables("filed_figures", "filed_for", "market_caps")`, and a feature reads
`filed.figures(view, "<item>")` and `filed.market_caps(view)`. The skill has all 40 items.

| Idea | Items | Member months with every input, S&P 500 / S&P 400 |
|---|---|---|
| Return on equity | net_income, equity | 97.6% / 96.4% |
| Accruals | net_income, operating_cash_flow, assets | 93.8% / 92.4% |
| Gross profit over assets | gross_profit, assets | 53.9% / 54.3%; in 2016 44.7% / 49.2%, in 2024 59.6% / 59.9% |
| Piotroski's score, this year's inputs alone | net_income, operating_cash_flow, assets, long_term_debt, current_assets, current_liabilities, gross_profit, revenue, a share count | 39.0% / 34.3% |
| Operating profitability with overheads | gross_profit, overheads | gross_profit alone 53.7% / 54.2%, overheads alone 53.2% / 47.4%; the two together are not counted |

From `workstreams/phase_2/results/filed_check_two_ways.json` (report 02b, Sections 2 and 3). Every one of them is far
above "enough values" (20 names in half of the months). Coverage is the narrower question:
a signal on half of the index is a signal about that half, banks and property left out.

**What it cannot read without a request**
- **More than one year back.** `filed.figures` gives the newest figure and the one a year
  before. Five years of margins or earnings (quality minus junk, stability, earnings
  volatility) are not handed over, and an earlier scoring day (`view.at`) reaches back to
  January 2016 and no further. The lab's table does hold figures made public from April 2009
  on, so this needs no pull: a request asks the lead to let the helper hand them over.
- **Prepaid costs, deferred revenue and accrued costs.** They are not among the 40 items,
  so the cash-based profitability of Ball and others (2016) cannot be built from its own
  parts. Operating cash flow over assets can, and is another definition.
- Invested capital has no item of its own: the definition says what it is made of.

### What is already seen

- **WS-02's eight rows**, above. An entry close to one of them goes to the owner before it is
  registered (`RULES.md`, 23 Dec).
- **The site's profitability factor is gross margin, net margin, return on equity and
  debt to equity** (`engine/screener.py`, `_score_profitability`). Its result alone has been
  read in both periods, as figures with no verdict: 2016 to 2021, S&P 500 +0.0061 (t 0.43)
  and S&P 400 -0.0134 (t -1.05) (`registry/ws-00.yaml`); 2021 to 2026, -0.0023 (t -0.20) and
  +0.0078 (t 0.72) (report 00, the baseline). So an entry on a margin or on return on equity
  is close to a row already seen: it goes to the owner before it is registered (`RULES.md`,
  23 Dec).
- **That factor is also one of the four controls**, and the controls skip the fourth quarter
  on about 84% of name-dates. An entry here can look new only because it repairs that. Its
  findings report says so beside the incremental row.

### The known limits that touch it

All are under "Known limits that stand" above, with their sizes in report 02b.

| Limit | What it asks of an entry |
|---|---|
| Gross profit is thinner in 2016 to 2018 | Give coverage by year |
| Banks and property companies have no gross profit and no current assets, and a bank's revenue is before its interest cost | The definition says what it does with them |
| Overheads are filed by about half of the companies | A blank is not a zero: a company that files none has costs elsewhere |
| A figure at another scale: 0.16% of member months at most in any item; share counts 0.13% | An entry on a change in the share count (Piotroski's) registers the size of change it treats as blank |
| Two bases with no second version: up to 5.6% of the cost_of_revenue figures put together from pieces | Known limit in the findings report |
| A line that can be below zero keeps a wrong sign (depreciation) | The same |
| net_income, equity, pretax_income, interest_expense, receivables and research_and_development come from tags that differ in meaning | An entry on the level of receivables or interest_expense gives the share from each tag (`filed.share_by_tag`) |
| A new holding company's small balance sheet before its merger | Known limit in the findings report |

**Two more from WS-06's review.** A feature built from counts, as Piotroski's is, takes the
difference of the counts first and divides after: two names with the same count must get the
same number. And a score from 0 to 9 has many equal values, so the ticker decides who is in
which fifth: read those rows with that in mind.

### The combination's steps, in order

The skill has the template and the words ("The combination entry, WSXX-ALL").

1. Settle the list. Two near copies count twice: look at how alike the entries rank the
   names, from rankings alone, before anything is registered.
2. Register every entry and `WSXX-ALL` in one commit.
3. Build every feature, and `research/lab/features/ws_XX/combined.py`.
4. Show enough values, one index a run, and commit each file. The two can run side by side,
   and take up to about seven minutes: `python -m research.lab.enough_values ws_XX sp500`,
   then `sp400`.
5. An entry that does not give enough is taken out by a dated line under `taken_out`, before
   the first run. Rename both files (`_run1`) and show the rest again.
6. Run the entries one at a time, each index's files committed before the next.
7. Run `WSXX-ALL` last. After step 6 has begun nobody leaves the list, whatever it shows.

WS-02 took all seven. Its files are the worked example of the combination.
