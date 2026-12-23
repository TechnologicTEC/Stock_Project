# WS-06 hand-over: price-based signals

Written 23 Dec 2026, from 9:31pm NZ (from the clock), after the findings report
was committed (`9c7581e`). It replaces the one before it.

## Where it stands

- **The findings report is written: `research/findings/ws_06.md`**, in Section
  8's template. It holds the table of all 13 entries, which is no longer repeated
  here.
- **All 13 entries are done, each once in both indexes, and every one is "not
  shown".** None of the 26 reports is stamped. None is run again.
- **None is put forward for promotion or for the watchlist**, and the report
  supports no change to the screener or the bots.
- The program's count of tests goes from 42 to 54.
- Nothing is pushed.

## What the hand-over before this one left out

It said that every entry is "not shown", which is true of the headlines at 21
trading days. It did not say that **4 of the 52 judged rows at 63 and 126 trading
days clear both bars at 5%**: SEASON in the S&P 500 at 126 (t -2.23) and in the
S&P 400 at 63 (t -2.73), MACD in the S&P 400 at 63 (t -2.11), all three on the
wrong side, and REVIND in the S&P 400 at 126 (t +2.59), on the predicted side.
They are no part of a tier's rule. The report shows all four and concludes
nothing from them. Nothing is proposed because of them.

## How the report is made

- `python -m research.workstreams.ws_06.findings` writes it. It reads committed
  files only and runs nothing again.
- **To change a word, change `findings_words.md` and run the script.** The report
  itself is not edited by hand: a test compares the two to the letter.
- The words hold no figure. Each place names the exact path of its figure in its
  file. The script writes nothing if a figure is typed by hand, or if a sentence
  points to a row that has no verdict. An error, not a blank, where a file does
  not hold what is asked.
- `tests/research/ws_06/test_findings.py`, 106 tests, reads the report's tables
  back and holds each cell to its result file by paths of its own.
- Figures quoted from papers are copied from
  `research/literature/ws-06-additions.md`. If a row there is renamed, the script
  stops and says so.
- **A commit of the words and the report alone gets the hook's short set, which
  does not hold these tests.** They run with any code change, with a hand-over
  and on GitHub. After such an edit they are run by hand.

## The references

All 17 papers in the report were looked up on 23 Dec 2026 (`citation-check`). 16
are verified by an index, and one, Barroso and Wang (2021), is a working paper no
index has: its own PDF was opened and agrees. The report's table says for each
what was read. For a paper cited only as the source of an idea, no more than its
record was checked.

## What is in the folders

| File | What |
|---|---|
| `research/findings/ws_06.md` | The findings report |
| `findings.py`, `findings_words.md` | What writes it, and its words |
| `CANDIDATES.md` | The list, its definitions, the decisions on it and the tier check |
| `candidate_shapes.py`, `results/candidate_shapes_*.json` | History, overlap and turnover of the ideas. No return |
| `features_match.py`, `results/features_match_*.json` | The 12 features beside the list's own script. No return |
| `rev1m_run.py`, `run_entry.py` | The run scripts. Not run again |
| `results/WS06-*` | Six files an entry |
| `research/literature/ws-06-additions.md` | Papers beyond the literature report |
| `research/lab/features/ws_06/` | One file a feature; `parts.py` is what several share |
| `tests/research/ws_06/` | The tests; `made_up.py` makes their closes |
| `research/registry/ws_06.yaml` | The 13 entries, with their results |

## Places where the rules, the skill or the code are unclear

1 to 7 are from the last hand-over; 8 to 10 are new.

1. **The tier rule does not cover a definition that is on Chen and Zimmermann's
   list and rated neither clear nor likely, beside a close relative that is
   clear.** LOWIVOL was one (theirs: IdioVolCAPM, "indirect"; IdioVol3F, clear).
   Settled as tier B for this entry only. The skill does not say it.
2. **How far a window may differ and the idea still be theirs is not written.**
   LOWVOL reads a year where their RealizedVol reads a month, and is tier A.
3. **Their table can disagree with their code.** RealizedVol's written definition
   speaks of residuals; its code takes the plain standard deviation. Who checks a
   tier has to open the code.
4. **`research/literature/ws-06-additions.md` is out of date on one point**: its
   part on Chen and Zimmermann rests on the 2021 paper, which has not got the name
   RealizedVol. The file is now outside this workstream's paths.
5. **By-sector rows can be blank with no reason given.** For INDMOM a sector that
   is one industry has one value, so it has no ranking. The run prints a numpy
   warning ("invalid value encountered in divide") and the report leaves the row
   blank. The headline is not touched.
6. **The S&P 400's clause is a sign and nothing more.** REVIND reads "on the
   predicted side: yes" on a mean IC of 0.00005. The findings report says that it
   is, in effect, zero.
7. **How a decision is to be worded.** `RULES.md` asks a new line to say "the
   owner". This workstream's records say "a project decision" and give no starter
   prompt, only what comes next, as decided for it on 23 Dec 2026.
8. **Section 8 asks for figures that Section 6.4 says may not be cited**
   (price-only, sector-neutral, fifths, blocks and more). Read here as: they are
   in the tables, marked "no verdict", and no sentence rests on one.
9. **In the S&P 400's reports the longer holds read two ways.** The first table
   says "no verdict" for every row; the table of both bars says "yes" or "no" at
   63 and 126 trading days. Read here as judged, by Section 6.4 ("The verdicts at
   63 and 126 trading days stay").
10. **Two counts of equal values in one report can differ.** For STEADY in the
    S&P 400 the fifths' own count is 67 of 88 months and the one beside the
    turnover is 68, because that one also counts names with no return. The report
    uses the first. And a three-year block takes its name from an entry's first
    year with a value, so "2023-2025" is a block that ends in May 2024.

## What comes next

- The lead's check of the branch, and the FDR step across the program. Each S&P
  500 report holds its input, `fdr_input/p`: the smallest of the 13 is 0.2807
  (SEASON, on the wrong side).
- The red team's reading of the report. Its "Risks to these conclusions" names
  the places to look at hard.
- No further WS-06 entry is registered or proposed. Any new one, or a changed
  definition, is a new idea and a decision of its own.
