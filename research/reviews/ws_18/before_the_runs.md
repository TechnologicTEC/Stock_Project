# WS-18, the final three: the check before the runs

Written 29 Dec 2026, from 8:10pm NZ (from the clock), by a checking session that did not build the features, on branch
`research/ws-18-final-three`, from `6407439` on. No return was read, no IC worked out, no entry and no gate run, no call
made, nothing pushed, and nothing of the workstream's was changed. Every figure below names its result file, in
`research/reviews/ws_18/results/`.

**Nothing found stops the runs.**

## Bottom line

1. **The values are right.** A second version, written blind from the registry's words and the lab's tables, gives the
   same value as the features in every one of the 50,953 member months of the S&P 500 and the 40,400 of the S&P 400, for
   WS18-RDM, WS18-OCFP and WS18-ALL, to the last digit. None differs, so there is none to name.
2. **Nothing is used before it was public.** Of 30,789 figures behind a value, 30,779 are dated on their filing day in
   SEC's facts, nine within eight days after, and one 111 days after. None is dated or used before its report was filed.
3. **The registry entries are the design's drafts**, word for word but for the six marked places. All 152 figures filled
   in are their result files'. Ruling F18 is in WS18-RDM word for word. The count of tests is 65.
4. **The features do what the definitions say, and the tests can fail.** Fifteen faults were planted one at a time, and
   each made a test of the workstream's fail.
5. **The three run scripts hand on only what the skill's lines make.**
6. **Twenty values followed by hand** from SEC's facts on disk to the value: all twenty hold.
7. Two things to put right in words, and five known limits, the largest of which touches under 0.2% of an entry's values.

## 1. The values, made a second way

**How it was made** (`own_values.py`, its opening text). Written before `research/lab/features/ws_18/`,
`research/lab/features/filed.py`, `combination.py`, `values_only.py` and `features_match.py` were opened, from the registry's
definitions, the skill, the design of the filed figures and the module that makes the table. It reads the four tables as
`run_settings` hands them over, and shares no code with those files. The rule for "the same value" is in the same text,
committed at `f9c0dd9` before any value was made: the same names have a value; every value within 1e-12 of the larger
(1.5e-12 for WS18-ALL); and every name the same rank in both.

**What it found** (`own_values_*.json`, `compare_values_*.json`)

| | S&P 500 | S&P 400 |
|---|---|---|
| Member months | 50,953 | 40,400 |
| WS18-RDM with a value, both versions | 15,375 | 10,572 |
| WS18-OCFP with a value, both versions | 37,178 | 27,789 |
| WS18-ALL with a value, both versions | 37,703 | 28,296 |
| A value in one version only, values apart, ranks apart | 0, 0, 0 | 0, 0, 0 |
| The same to the last digit | all | all |
| Figures behind them with the same tag, period and day | 15,996 and 48,339 of the same | 10,778 and 37,854 of the same |

- The two versions' hashes of every value are equal in both indexes.
- WS18-ALL was compared twice: the second version's combination of its own two, and of the features' two. Both are the
  features' own to the last digit, so the combination's arithmetic holds by itself.
- The features were run on all 101 months of both indexes for this. None stopped.

**One slip of this session's**, put right before any value was written: the second version's summary stopped on a name with
no SIC code (`67c1248`). No value was made differently.

**One choice the registry's words leave open.** Where a year as filed and twelve months put together end on the same day,
which is "the newest twelve months"? The second version took the year as filed and counted the other reading beside it: it
would change 36 values of WS18-OCFP in the S&P 500 and 6 in the S&P 400, none of WS18-RDM, and through the ranks 1,050 and 2
of WS18-ALL. The features take the figure first made public, and the year where both came on one day. The two agree on
every value. A known limit of the words, not a difference.

## 2. The days

**The rule** (`days.py`, committed at `9c3638a` before a facts file was opened): each figure behind a value, held to the
first day a fact of its tag was filed for a period that ends on its last day, in SEC's facts files on disk.

| | S&P 500 | S&P 400 |
|---|---|---|
| Figures behind a value | 17,682 | 13,107 |
| Dated on the filing day | 17,678 | 13,101 |
| One day after | 4 | 4 |
| Eight days after | 0 | 1 |
| More than ten days after | 0 | 1 |
| Dated or used before its report was filed | 0 | 0 |
| With no such fact on disk | 0 | 0 |

(`days_sp500.json`, `days_sp400.json`.) A day later than the filing day is SEC's acceptance day: late, never early.

**The one figure named**: NJR (S&P 400, company number 0000356309), operating cash flow, twelve months to 30 June 2016, dated 22
November 2016, where the nine months that end on that day were filed on 3 August 2016. It stands behind 2 values of
WS18-OCFP, scored on 30 November and 30 December 2016, and 2 of WS18-ALL. Followed in its facts file:
- its annual report of 22 November 2016 gave the year to September 2016 under the second tag, and the year to September
  2015 under the first tag for the first time;
- so from that day the first tag has twelve months to June 2016 (390,947 + 96,599 - 379,760 = 107,786 thousand), and the
  second tag has the newer year to September 2016 (142,630 thousand);
- the definition takes the first tag that has one, "even if [the second] is newer" (the design, Section 5).

Nothing in it was public later than its day. It is the definition at work, and it is sized in Section 6, limit 1.

## 3. The registry entries

(`registry_held.py`, `registry_held.json`.)

- **The words.** `research/registry/ws_18.yaml` is the yaml of the design's Section 6 word for word, line breaks aside,
  but for the six places marked `<...>`: the day, the session, and for each of the two entries its likenesses and its
  coverage. No draft speaks of WS18-NSI as an entry.
- **The figures filled in.** 56 likenesses and 20 coverages for each entry, 152 in all, each the result file's figure
  rounded to the decimals the entry gives (`values_only_sp500.json`, `values_only_sp400.json`). All 28 rows already seen
  are there for each. None is wrong.
- **The lines.** WS18-RDM: one row at 0.50 or over, the valuation factor in the S&P 500 (0.5104); in the S&P 400 the
  largest is 0.4561. Every other row is under 0.28, as F18 says: the largest is 0.2711. WS18-OCFP: the largest is 0.6344
  and 0.5607, under 0.80.
- **Ruling F18** is in WS18-RDM's entry in quotes, all 113 words of it as `LOG.md` has them.
- **Seeds, tiers and signs**: A, +1, 18000002; A, +1, 18000003; B, +1, 18000004, as the drafts have them. Each seed is in
  18,000,001 to 18,999,999 and is written once in the whole registry. The lab's own check accepts each as registered and
  unchanged since its first commit, and names no problem in the file.
- **The count of tests is 65**: 41, 13, 8 and 3 (`research.lab.registry.test_count`).

## 4. The code

**Does each feature do what its definition says, and nothing more?** Yes. `parts.py` is 39 lines: the lab's figure of
the item, kept where the entry says (research spending at or above zero), over the lab's market cap of the day, with the
names in the entry's range of SIC codes taken out. One division, nothing before it. Section 1 is the measure of it.

**Can anything dated after the as-of day reach a value?** Not through the code.
- The view hands over only rows dated on or before its day, and holds no later row.
- The market cap, the SIC code and whose filings are read from the rows dated the as-of day itself. Planted: the newest
  cap or code up to the day where the day has none, and the table's first cap. Each fails a test.
- The helper has no lower limit on a figure's age. It needs none: the table holds no period that ends after its own day
  (the design of the filed figures, rule 11). The second version asks for it outright and agrees everywhere.
- What remains is known and stated in the design: the SIC code is today's; a figure filed on the as-of day after the
  close is used; the lab's lists were ruled in 2026.

**A row of the design's tables that no test holds?** None found. Every row of Sections 2, 4 and 5 that code can show has a
test in `tests/research/ws_18/test_the_two.py` or `test_combined.py`. Two rows are the lab's and not the feature's: whose
market value it is, and whose filings a name is handed. The second version reads `filed_for` itself and agrees.

**A test that could not fail?** None found among those tried (`planted_faults.py`, `planted_faults.json`). With no fault
all 42 pass. Each of fifteen faults fails one test or more:

| Fault planted | Tests that fail |
|---|---|
| The newest market cap up to the day, where the day has none | 2 |
| The first market cap in the table | 34 |
| The newest SIC code up to the day, where the day has none | 2 |
| A name with no SIC code has no value | 2 |
| A blank read as zero where the lab says it may be | 4 |
| A blank, or a figure the lab blanks, filled by the second tag | 2 |
| A figure 201 days old used | 2 |
| Research spending below zero kept | 1 |
| A filed zero of research spending blank | 1 |
| A negative cash flow blank | 1 |
| SIC code 6999 given a cash flow value; SIC code 6000 given one | 1; 1 |
| Only property trusts left out of the cash flow entry | 2 |
| Property trusts given a research value | 2 |
| Banks and insurers left out of the research entry | 2 |

**The three run scripts.** `rdm_run.py`, `ocfp_run.py` and `all_run.py` differ only in their opening text and in which
feature they name. Each starts the scratch database, takes `run_settings.for_index(index)`, makes
`settings.config(settings.months_in(), purpose="new_feature", source=settings.source(), tables=settings.lab_tables(...))`
with the four tables, and calls `harness.evaluate`. No seed, tier or other setting is passed by hand, and all runs inside
`pull.no_network()`. Each entry reads all four tables: a test shows that each stops without any one of them. The three
keys the last line prints are in a real report (WS02-ALL's, in the S&P 400; looked up by hand, in no result file).

## 5. By hand

**The draw** (`by_hand.py`, its rule committed at `4954dba`; the draw at `b403cc5`): in each index five values of
WS18-RDM and five of WS18-OCFP, in the order of a hash of the index, entry, month and key, one for each company. WS18-ALL
has no figure of its own and was not drawn.

**Followed** (`by_hand_followed.csv`, `by_hand.json`): each figure from the facts file of the company the lab names, piece
by piece; the report that gave the last piece and its filing day; the market cap; the value.

- All twenty hold: the figure made by hand is the table's, the filing day is the lab's day, and the value is the drawn
  value. In all twenty the market cap is the universe table's share count times its close.
- Fifteen are twelve months put together from three pieces, five a year as filed. Two are from the second tag: MDT's
  research spending and CBRL's cash flow.
- Seen on the way, each as the lab's rules say: pieces as first filed where a later report gives another value (MDT, NVST
  and GMED); a report filed on the scoring day itself (AVNT, 30 April 2021); a company with research spending on disk for
  its full years alone (TEL).

## 6. What was found, by kind

### Stops the runs

**Nothing.** No value of any entry differs in either index, nothing not public on the day reaches a value, and no run
script does other than the skill says.

### To put right, but it changes no value and no run

1. **Which baseline the valuation factor's rows are from.** Both entries quote its 2021 to 2026 rows as +0.0218 (t 1.17)
   and +0.0249 (t 1.48), which are report 00's, as the drafts had them. The lab's own baseline of 28 Dec 2026 gives
   +0.0218 to +0.0219 (t 1.16 to 1.17) for the S&P 500 and +0.0229 to +0.0230 (t 1.35) for the S&P 400
   (`phase_2/results/returns_baseline_compare.json`, "with_the_returns_too"). The registry's words are not changed after
   registration. The findings report, which must give these rows beside a clear result (F7, F18), says which record it
   quotes.
2. **The lead's files still say 62 tests.** `research/HANDOFF.md` has 62, and `PROGRAM.md` Section 7 has no WS-18. Both
   are on the workstream's list for the lead already. The count is 65.

### Known limits

For the findings report, under "Data". None changes a value against its registered definition.

1. **The first tag is taken even where the second has a newer figure** (`first_tag_older_*.json`). Values that stand on a
   figure older than one the second tag has: WS18-RDM 25 of 15,375 (2 companies) and 4 of 10,572 (2); WS18-OCFP 28 of
   37,178 (11 companies) and 41 of 27,789 (13). The two figures are up to 34% and 36% apart for the cash flow, and over 10%
   apart in 16 and 15 of those values. NJR's two are among them. It is the registered rule, and under 0.2% of each
   entry's values.
2. **A year as filed and twelve months put together for one day**: the words do not say which. 42 values of WS18-OCFP
   turn on it (Section 1). Both versions read it the same way.
3. **Pieces as first filed.** Twelve months add a year, a part and an earlier part, each as first filed, so a later
   restatement of one piece is not in the sum unless the lab's rule of 10% blanks it. Seen three times among the twenty.
4. **A report filed on the scoring day is used**, whatever the hour. Seen once among the twenty. The design states it.
5. **Ten figures are dated after their filing day**, by one day (8), eight days (1) and 111 days (1). Late, never early.

## 7. What could not be checked

- **The market cap behind each value**, beyond the share count times the close in the universe table. Its count's own
  filing was the market caps' review's ground, not this one's.
- **SEC's acceptance day.** It is not in the facts files, so the lab's day was held to the filing day alone.
- **Whose filings a name is handed.** `filed_for` was taken as handed over. The twenty were followed in the facts file of
  the company number it names; that the number is the right company was not read in a filing.
- **The likenesses themselves.** The registry's figures were held to `values_only_*.json`. Those files were not made again
  from the data here.
- **The tier.** That each idea is "clear" in Chen and Zimmermann's list was not opened again.
- **The harness and the returns.** Nothing was run. That a run takes what the scripts hand on rests on their tests, which
  stand the harness in, and on WS-02's runs by the same lines.
- **The combination's own function** is the lab's and was read, not tested again; the second version's arithmetic agrees
  with it on every value.
- **Fifteen faults are not every fault**, and twenty values followed by hand show how a value is made, not how often one
  is wrong.

## 8. The files

| File | What |
|---|---|
| `own_values.py`, `results/own_values_sp500.json`, `_sp400.json` | The second version, the rule for "the same", its counts and hash. Its values are in the data folder's `scratch/ws_18_review/`, held to the hash in the result |
| `compare_values.py`, `results/compare_values_*.json` | The second version beside the features' own |
| `days.py`, `results/days_*.json` | The days |
| `registry_held.py`, `results/registry_held.json` | The registry entries |
| `planted_faults.py`, `results/planted_faults.json` | The fifteen faults |
| `by_hand.py`, `by_hand_followed.csv`, `results/by_hand_draw.json`, `results/by_hand.json` | The twenty by hand |
| `first_tag_older.py`, `results/first_tag_older_*.json` | The size of limit 1 |
| `tests/research/ws_18/test_review_*.py` | 78 tests of these scripts |
