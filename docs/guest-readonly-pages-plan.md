# Plan: open the Screener, Validation and Trading Bot pages to the guest demo, read-only

**Written:** 3 Dec 2026 (NZ) | **Asked for by:** the owner, in the review of the
research audit (decision 7) | **Branch:** `guest-readonly-pages` (this file
only) | **Status:** a plan. Nothing is built.

## Why

The feature audit graded how much each page helps a visitor understand the
project. Seven rows are graded High. A guest can open the pages behind only
three of them (the Home dashboard, the projection on Health, and the guest
demo itself). The other four sit on pages a guest is turned away from: the
Screener and its score, index validation, the Trading Bot page and the five
strategies.

So a visitor on the demo sees a portfolio tracker, and none of the three
things that make the project what it is: the explainable score, the honest
test of it, and the bots.

## What a guest can do today (read from the code)

- **Five pages are open:** Dashboard, Holdings, Health, Backtest, Assistant
  (`GUEST_PAGES` in `engine/auth.py`).
- **A guest is already read-only.** Every guest shares one demo account, and
  `db.session.is_read_only()` is true for it. The Holdings and Backtest pages
  hide their save controls when it is.
- **A guest borrows three of the site's keys and no others:** Finnhub, FRED
  and the SEC user-agent (`shareable` in `engine/credentials.py`). The Alpaca
  and Gemini keys are not lent.
- **Page views are counted by role** since 3 Dec, so guest views of any newly
  opened page will show up in the counts.

## What each page would show a guest

"Stored" below means a result a scheduled job already wrote. Showing it costs
no outside call.

### Screener (`app/pages/2_screener.py`)

| Part | Today | For a guest |
|---|---|---|
| The two leaderboards (stored), with the measured track record of the ranking | Shown | **Shown, unchanged** |
| "Add to watchlist" buttons on the leaderboard, and the watchlist box | Write to the viewer's watchlist | **Hidden.** The demo account is read-only |
| "Choose what to screen" and "Run screener" | Calls Finnhub and Alpaca for each ticker picked | **Hidden** (see question 3) |
| "Save today's scores" | Writes saved scores | **Hidden.** It is also one of the audit's CUT rows |
| The per-ticker factor breakdown | Shown after an on-demand run | Not reachable without a run (see question 3) |

### Validation (`app/pages/6_validation.py`)

| Part | Today | For a guest |
|---|---|---|
| Index validation result (stored), with its "not statistically significant" label | Shown | **Shown, unchanged.** The label is protected and stays |
| "Run validation" on one ticker | Minutes of work; reads SEC filings, analyst history, optionally news tone | **Hidden** |
| "Run pooled validation" | The same, for every holding | **Hidden** |
| Score-band table, scatter chart, factor table | Shown after a run | Not reachable without a run |

### Trading Bot (`app/pages/11_bot.py`)

| Part | Today | For a guest |
|---|---|---|
| Equity curves, the SPY line, rankings, decisions and refusals (all stored) | Shown | **Shown, unchanged** |
| "Stop this strategy" and "Resume trading" | Owner only (`can_control`) | Already hidden for anyone but the owner. No change |
| Live positions from Alpaca | Shown when the viewer can read the bots' keys | **Not available:** a guest is not lent the Alpaca keys. The page already copes with that (a friend is in the same position). The plan keeps it that way |

## What would change in the code

Small, and all of it behind the existing read-only switch.

1. `engine/auth.py`: add `screener`, `validation` and `bot` to `GUEST_PAGES`.
2. `app/pages/2_screener.py`: when `is_read_only()`, hide the watchlist
   controls, the on-demand screen and the save button, and say so in one line.
3. `app/pages/6_validation.py`: when `is_read_only()`, hide the two run
   buttons and their options, and say so in one line.
4. `app/pages/11_bot.py`: no control change. Check what the page says to a
   viewer with no Alpaca keys reads sensibly for a visitor.
5. `app/_auth.py`: the message a guest sees on a closed page lists the open
   pages by name. Update the list.
6. No schema change, no new table, no job change, no bot change.

## Tests to write first

Each is a page test run as the guest identity, in `tests/`.

- A guest can open each of the three pages (and still cannot open News,
  Paper Trading, Creator Signals or Settings).
- On each page, as a guest: none of the hidden controls is on the page.
- On each page, as a guest: opening it makes no outside call and writes
  nothing. The fakes for Finnhub, Alpaca and SEC fail the test if called.
- The Validation page still shows the "not statistically significant" label
  to a guest when the stored result is not significant.
- The Bot page shows a guest no Stop or Resume control, and does not ask
  Alpaca for anything.
- An owner and a friend see every control they see today (nothing regresses).
- A guest's view of each page is counted once, under the guest role.

## Checks before anything is merged

- **One thing I have not verified and will, first:** that the stored
  leaderboard, the stored validation result and the bot tables are readable
  by the guest identity on the real database. They are shared tables, not
  per-person ones (`_USER_SCOPED_MODELS` in `db/session.py` lists seven
  per-person tables and none of these). The website connects as the
  least-privilege role with row-level security since 2 Dec, so I will confirm
  it with a read-only query as that role rather than assume it.
- A local run as a guest, with screenshots of the three pages, shown to the owner.
- The full test suite.

## Risks

- **The Validation page's numbers are known to be too kind.** The research
  audit found the stored index result does not survive the survivorship and
  split corrections. Opening the page puts those numbers in front of
  visitors before Phase 1 replaces them. See question 1.
- **The bot page shows each paper account's holdings and every decision.**
  They are paper accounts and hold no personal data, but it is a public site.
  See question 2.
- **Load.** A guest's page load reads stored results only. The free Space's
  memory and the database's 5 GB monthly transfer are the limits; the three
  pages add reads of results already cached for the owner. I will measure
  the size of what one guest page load reads before merge.
- **Rolling back** is one line: take the three keys out of `GUEST_PAGES`.

## Questions for the owner

1. **Validation: open it now, or after Phase 1?** My recommendation: open the
   Screener and the Trading Bot page now, and open Validation now too, with
   one plain line above the stored result saying the research audit found it
   overstated and a corrected test is being built. That keeps the honest
   warning in front of visitors rather than hiding the page. The alternative
   is to hold Validation back until Phase 1 has reported.
2. **Trading Bot: is it fine for anyone to see the bots' holdings, decisions
   and returns?** My recommendation: yes. They are paper accounts, and the
   refusal log is the most honest part of the project.
3. **Screener: stored leaderboards only, or may a guest also score a ticker
   on demand?** My recommendation: stored only, for now. An on-demand screen
   spends the site's Finnhub allowance (60 calls a minute, shared with the
   scheduled jobs) on anonymous visitors. The cost is that a guest never sees
   the per-ticker factor breakdown, which is the "explainable" part. A middle
   path, if you want it later: show the stored breakdown for the top few
   leaderboard names, which needs no outside call.
4. **A read-only banner?** My recommendation: one short line at the top of
   each of the three pages for a guest: "Demo view: read-only. Sign in to run
   your own screens."

## Out of scope

News, Creator Signals, Paper Trading and Settings stay closed to guests.
Nothing here changes what an owner or a friend sees.
