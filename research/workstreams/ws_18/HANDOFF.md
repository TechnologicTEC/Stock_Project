# WS-18 hand-over: the final three

Written 28 Dec 2026, from 10:35pm NZ (from the clock). It replaces the one of 9:50pm that night.

## Where it stands: stopped before registration, by ruling F13

- **The first check of the share counts counts, and passes.** All 69 reports are on disk. All forty values, twenty in each index, are held to a filing and right.
- **The second check, of the companies whose count fell most, does not pass in the S&P 500.** All twenty are held to a filing. **Four of the S&P 500's ten are wrong, where the ruling allows two.** One of the S&P 400's ten is wrong, which is within it. So it comes back for a ruling.
- **Nothing is registered, built or run.** `registry/ws_18.yaml` does not exist, and the program's count of tests is still 62. **The measures from values alone (coverage, likeness) were not started**, since the work stops at a check that fails. No return was read and no IC worked out.
- `main` is still at `c975192`, which the branch holds. Nothing is pushed.
- No definition, line or size rule was changed. The rulings F1 to F14 are in `LOG.md`, the design in `design.md`.

## What the second check found

The value is the fall in the share count over a year: +0.20 is a fifth fewer shares. "Months" is how many member months the drawn value stands in.

**The five that are wrong**

| Index, number | Key | The value | What the filings say | The value's two counts | The filings' two counts | Months | Why |
|---|---|---|---|---|---|---|---|
| S&P 500, 1 | A | +0.4755 | +0.0129 | 612,000,000 to 321,000,000 | 325,521,700 to 321,337,443 | 3, from 2017-07 | Shares issued, for shares outstanding: 287 million were in treasury, and were then retired. From the balance sheet's count |
| S&P 500, 2 | SEE | +0.3177 | +0.1301 | 229,996,518 to 156,925,124 | 180,394,303 to 156,925,124 | 3, from 2018-12 | Shares issued, for shares outstanding: the first cover gives the larger count, and its own balance sheet gives both |
| S&P 500, 4 | CPAY | +0.2936 | +0.0211 | 122,850,784 to 86,781,185 | 88,648,486 to 86,781,185 | 4, from 2019-12 | The same: the first cover gives the shares issued |
| S&P 500, 7 | JBHT | +0.2127 | +0.0052 | 106,258,961 to 83,657,096 | 106,258,961 to 105,705,006 | 3, from 2021-03 | The second cover's shares held by non-affiliates were filed as the count outstanding |
| S&P 400, 1 | FFIN | +0.4766 | -0.0468 | 271,404,268 to 142,051,466 | 135,702,134 to 142,051,466 | 3, from 2020-05 | A split put in twice: the first cover already had the two for one of June 2019 in it. The count rose |

**The fifteen that are right**, each equal to its reports' own figures: DD, DVA, MPC, DVN, SIG and EBAY in the S&P 500 (+0.1958 to +0.2940); CAR, LOPE, HTZ, AN, XPO, BLDR, AZTA, VVV and TRN in the S&P 400 (+0.2490 to +0.3088).

The exact counts of all sixty, the documents, and what changed each count where the report says: `share_counts_said.csv` and `share_counts_second_said.csv`. The verdicts: `results/share_counts_check.json` and `results/share_counts_second_check.json`.

**What to know for the ruling**
- The five values stand in 16 member months, of 36,924 with a value in the S&P 500 and 28,864 in the S&P 400. **That is only the values drawn.** The same companies' values in the months beside them, and any smaller error of the same kind elsewhere, were not looked at.
- **Every one of the five puts its company too high.** Two of the three largest values of the S&P 500, and the largest of the S&P 400, are not real. In each index these are the names that the entry would rank first.
- A wrong count can come back a year later on the other side, as the count before (design, Section 3).
- **None of the five is new. Each fault was already on the program's record, and none of those records reaches the filed counts that this entry reads.** The design names that limit for the market caps' rulings alone.

  | Key | Where it was already seen |
  |---|---|
  | CPAY, JBHT | Ruled for the market caps (ruling J): `phase_2/market_cap_count_rulings.csv`, the same two reports |
  | A | `phase_2/market_caps_cover_list.csv`: "The balance sheet's tag holds the shares issued". That note stands on 105 of the list's 436 rows |
  | SEE | `research/reviews/market_caps_review.md`, issue 3: the company corrected the cover by an amendment of 27 Nov 2017, to 180,386,348, and the lab keeps the first value filed |
  | FFIN | `phase-1/split_list_rulings.csv`: "A count restated BEFORE a split takes effect is scaled a second time by the lab". It was called a fault of its own kind, and not counted |

- That cover list sets 436 reports' covers beside their own balance sheets, and finds the balance sheet right in 30 and the cover in 404. It was made for the market caps. How much of it touches this entry's values was not measured.
- The three readings were not moved. SEE is the only one of the five where the company did buy back a good part: 13%, read as 32%.

**What a ruling could say. None of these was measured, and none is proposed as measured:**
1. The five are known limits, and the work goes on to the measures as designed.
2. The months whose count a report shows to be wrong are blanked, or take the report's own count, by a list. The records above are a start on one. The ruling would need to say how far the search goes.
3. The cover's count is held to the same report's balance sheet before it is used. That is a change to the definition, before any result is seen, and its cost in coverage would be measured first.
4. WS18-NSI is dropped and not replaced (F2). Then WS18-ALL is of two, with what the design's Section 6 says of that.

## The pull

- 109 calls, 109 reports, none failed (rulings F12 to F14). `share_counts_pull.py`; the reports are in `raw/edgar_phase1/filings_read/ws_18_share_counts/`, and the manifest is in git. **Every call ruled is spent.** Another needs a new word.

## What comes next, in order

1. **The ruling on the second check.** It is recorded word for word before anything is done under it. If it changes the definition, the design and the draft entry are changed in a commit of their own before any value is measured, and the two draws are of the definition before.
2. **The measures from values alone** (design, Section 8, item 3), by a rule committed first, on the tables now on `main`, named by their hashes. The pattern is `ws_02/candidate_values.py`. `share_counts.nsi` is the entry's value as it was drawn, and `share_counts_second.all_months` makes every member month of it, about a minute and a half with both indexes side by side.

   | Entry | The line | At or over it, with any row already seen, in either index |
   |---|---|---|
   | WS18-NSI, WS18-RDM | 0.50 (F10) | Stop before registration and show it |
   | WS18-OCFP | 0.80 (F6) | Dropped, not replaced, and WS18-ALL changed as Section 6 says. Under it with every row: goes ahead |

   An entry with too few values, by the one test in `RULES.md`, is dropped, and that is said.
3. **Registration** in one commit, from the drafts of Section 6. Only the date, the session and the places marked `<...>` are filled in, with the second check's result beside the first's. The count of tests becomes 62 plus the entries registered.
4. **Then a session of its own builds the features, test first, and runs nothing.** After it: `enough_values` in both indexes, and the runs one at a time, the combination last.
5. A clear result for WS18-OCFP is always reported with its three rows beside it, and with the words that two of them already leaned the same way (F7). After these entries the search closes, whatever they show (F3).

## For the lead

- The ruling, above.
- `PROGRAM.md` Section 7 has no WS-18.
- The branch holds one file outside a workstream's own paths, the pull's manifest under `research/data/raw/`. Ruling F14 allows it.
- FFIN's split is rightly in the lab's list; it is the count of 30 April 2019 that already had it. The same fault in other names was not looked for here.

## Starter prompt for the next session

> You are a workstream session: WS-18, the final three. Follow research/RULES.md. Work in the worktree of branch research/ws-18-final-three; its working copy should be clean. Start only when a ruling on the second check of the share counts is given with this prompt; if there is none, stop and say so. Set RESEARCH_DATA_ROOT to the main folder's research/data.
> Merge main if it has moved. Read research/HANDOFF.md, then this workstream's HANDOFF.md, LOG.md and design.md whole. Record the ruling first, word for word, in this workstream's log. Carry it out as it says, and no further.
> Then do steps 2 and 3 of "What comes next" in this hand-over, in their order, with their stops: the measures from values alone by a rule committed first, and the registration in one commit. Read no return and work out no IC. Make no call. Build no feature file and run nothing.
> Then bring the records up to date, with a starter prompt for the session after, which builds the features test first and runs nothing. Stop there and push nothing.
