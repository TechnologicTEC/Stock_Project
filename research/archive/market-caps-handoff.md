# The hand-over's section on the market caps (superseded on 26 Dec 2026; kept for its detail)

**Everything below is as `research/HANDOFF.md` held it at the commit before this file, moved here word for word on 26 Dec 2026** so that the hand-over holds only what still has to be known.
"Above" and "below" in it mean that file as it stood. Its list of what the next session does is done. Where this and `HANDOFF.md`, the registry, `LOG.md` or `CHANGELOG.md` disagree, they win. It is a record: it is not added to and not reworded.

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

