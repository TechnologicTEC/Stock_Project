# The hand-over's section on the filed figures (superseded on 26 Dec 2026; kept for its detail)

**Everything below is as `research/HANDOFF.md` held it at the commit before this file, moved here word for word on 26 Dec 2026** so that the hand-over holds only what still has to be known.
"Above" and "below" in it mean that file as it stood. Its decisions are carried out. Where this and `HANDOFF.md`, the registry, `LOG.md` or `CHANGELOG.md` disagree, they win. It is a record: it is not added to and not reworded.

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

