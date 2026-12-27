# WS-18 log

## 2026-12-27 · The rulings this workstream starts from, word for word (3:26pm NZ, from the clock)

Given at the start of the design session, and recorded before anything else was read for it or written.

- F1. The search ends with three ideas: net share issuance over a year, research spending over market value, and operating cash flow to price. Each is registered once and run once in each index, with the combination entry the rules ask for.
- F2. None is added, swapped or varied. If an idea cannot be defined from a source that was read, or gives too few values, it is dropped before the first run and not replaced.
- F3. After these entries the search closes, whatever they show. It opens again only for a new source of data or a longer history, by a new ruling.
- F4. No entry is registered or run before the returns are on main and the last tables are made. This session writes the design and stops.
- F5. This workstream is numbered 18 and uses the paths and the seed range that go with that number.

The branch is `research/ws-18-final-three`, started from `4d43c77`, the last commit of `lead/next-workstream`.

## 2026-12-27 · The design (3:26pm to 3:45pm NZ, from the clock)

**Done**
- `895dff6` the five rulings, above. The short set: 320 passed, 43.37 s.
- `649f658` `design.md`, before its review. The short set: 320 passed, 43.54 s.
- `87a252c` the design corrected after its review. The short set: 320 passed, 33.47 s.
- The commit that holds this line: the hand-over and this entry. It runs every research test. Its own pass line and time cannot be in it, and are given in the session's last message.

**Found**
- Research spending's figure is confirmed from the table itself: 0.70% a month, t 2.75. In the first paper's own years it is 0.47, t 1.38.
- All three ideas are "clear" in Chen and Zimmermann's list, table and code (commit `9f05339`): `ShareIss1Y`, `RD`, `cfp`.
- No source that was read counts a company that files no research spending as a zero. 68.6% of the S&P 500's member months and 73.3% of the S&P 400's have no figure.
- The lab's list of splits starts in January 2016, and WS18-NSI would have needed it from mid-2014. **The review found this and the first draft had missed it.** Such values are blank, and the entry has about 87 months.
- WS18-OCFP is close to three rows already seen. It waits for a ruling.
- The list's evidence for `cfp` seems to quote the row of the paper above the right one. Its code is of the right measure.

**The review**: a subagent that did not write the design. Twelve points, six of them to be fixed before use. Each was checked against its source and each stands. `design.md`, Section 11, says what was done.

**Not as it should be**
- One command was typed with an empty here-document in it. The hook refused it before it ran, and no file was touched.
- NBER's site refused the working paper on research spending. The published paper was read from its authors' firm's site instead.
- Desai, Rajgopal and Venkatachalam's published pages are a scan with no text. A text copy was read.

**Not done, by the rulings**: no entry registered, no feature built, no run, gate, baseline or bound, no return worked out, the data folder not opened, no call to SEC, Alpaca or Finnhub, no push.
