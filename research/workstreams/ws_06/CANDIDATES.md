# WS-06: the list of proposed tests

Written 23 Dec 2026, before any of these was registered and before any result
of any of them was computed. **Nothing here is registered.** The definitions
are fixed by this file's first commit: a later change to one is a new idea and
is said to be one.

Figures of history, overlap and turnover are from
`results/candidate_shapes_sp500.json` and `candidate_shapes_sp400.json`
(`candidate_shapes.py`; it reads prices and no return). Figures of papers are
from `research/literature/ws-06-additions.md` and
`research/literature/ws-06-price.md`.

## The owner's rulings on this list (23 Dec 2026)

Added after the list was committed. No definition below was changed.

- "Approved: the 13 as CANDIDATES.md defines them, WS06-REV1M first, tier A."
- "All 13 are run, whatever the first ones show. If one can't be run, it stays
  on the list with the reason. A changed definition is a new idea and comes to
  me first."
- "Tier A means the idea is a clear or likely predictor in Chen and
  Zimmermann's Open Source Asset Pricing." Before the next entry is registered,
  the others called tier A below are checked against their list, with its name
  for each. "One that is not on it is tier B. Where Hou, Xue and Zhang
  disagree, say so in the prior evidence."
- "REVIND's definition stands as committed, whatever REV1M's sector-neutral
  row reads."
- Entries 5, 6, 11 and 13 are not built before it is ruled how a feature gets
  SIC codes and SPY's closes.

## Rules that hold for every entry

- **A higher value is the one predicted to do better, so every predicted sign
  is +1.** The harness does not turn a feature round: its top fifth, the
  figure over SPY and the turnover are always about the highest values. The
  minus sign, where there is one, is in the definition.
- **C is the split-adjusted close.** It is the only price the lab hands a
  feature. So a past return here has no dividends in it, where the papers'
  have. The returns the harness predicts do include them.
- The newest close is at most 14 days old, or the name has no value.
- "Month end" is a name's last close of a calendar month. "Last month" is the
  calendar month that ends on the scoring day.
- Each is one entry, for both indexes, at 21 trading days.
- The proposal is to run the whole list, whatever the first ones show.

## The 13, in order

Months lost are out of 101 (January 2016 to May 2024) and are the same in both
indexes. "New" is the share of the top fifth replaced each month in the S&P 500.

| # | ID | Tier | Definition | Lost | New |
|---|---|---|---|---|---|
| 1 | WS06-REV1M | A | less last month's return: -(C at this month end / C at the one before - 1) | 2 | 79% |
| 2 | WS06-LOWVOL | A | less the standard deviation of the last 252 daily returns | 13 | 8% |
| 3 | WS06-SEASON | A | the return of the same calendar month one year before the month held | 13 | 80% |
| 4 | WS06-HIGH52 | A | C / the highest close of the last 252 trading days | 13 | 48% |
| 5 | WS06-REVIND | A | WS06-REV1M less its mean over the index's members with the same two-digit SIC code, 5 names or more | 2 | 78% |
| 6 | WS06-INDMOM | A | the mean return of the last 6 months, the latest included, over the index's members with the same two-digit SIC code, 5 names or more | 7 | 36% |
| 7 | WS06-GOLDEN | B | 50-day average of C / 200-day average of C - 1; above zero is a golden cross | 10 | 23% |
| 8 | WS06-RSI | B | less the 14-day RSI, Wilder's smoothing, over the last 100 closes | 5 | 71% |
| 9 | WS06-MACD | B | (12/26-day MACD line less its 9-day signal line) / C, over the last 100 closes | 5 | 84% |
| 10 | WS06-BOLL | B | less (C - its 20-day average) / the standard deviation of those 20 closes | 2 | 81% |
| 11 | WS06-LOWIVOL | A | less the standard deviation of last month's daily returns that SPY's do not explain, 15 days or more | 1 | 59% |
| 12 | WS06-STEADY | B | share of up days less share of down days, from 252 to 21 trading days ago | 13 | 21% |
| 13 | WS06-RESMOM | B | 36 monthly returns regressed on SPY's; what is left over in months 12 to 2 before the hold, summed, over its own standard deviation | 37 | 31% |

SIC codes are the ones in the lab's universe table: today's code applied to the
past (known limit WS00-L1). The groups of 5 or more cover 87% of the S&P 500's
name-months and 81 to 82% of the S&P 400's.

## The tier check (23 Dec 2026)

Added after the list was committed, before any of these entries was registered.
No definition is changed, and the tier column above is as first written.

**Settled that day, a project decision:** tier A is LOWVOL, SEASON, HIGH52 and
INDMOM. Tier B is REVIND, LOWIVOL, GOLDEN, RSI, MACD, BOLL, STEADY and RESMOM.
All 12 are registered together. No paper read gives a reason why a tier B entry
would work in one index only, so each says "none".

Checked against `SignalDoc.csv` of Chen and Zimmermann's own repository
(github.com/OpenSourceAP/CrossSection), release v2.1.0, 331 signals; SHA-256
begins `0ceb11020c2138c2`. Its column "Predictability in OP" holds the rating:
`1_clear`, `2_likely`, `4_not` or `indirect`. The ratings below are the same in
every release that has the signal, from v1.2.0 (March 2022) on.

| # | Entry | Its name there | Rating | How ours differs | Tier proposed |
|---|---|---|---|---|---|
| 2 | LOWVOL | RealizedVol, "Realized (Total) Volatility" | clear | one year of days, theirs one month | A |
| 3 | SEASON | MomSeasonShort, "Return seasonality last year" | clear | none but dividends | A |
| 4 | HIGH52 | High52, "52 week high" | likely | none that matters | A |
| 5 | REVIND | not there | none | STreversal is the plain kind; no signal is a reversal against the industry | **B** |
| 6 | INDMOM | IndMom, "Industry Momentum" | clear | equal weights inside the index, theirs by size | A |
| 11 | LOWIVOL | IdioVolCAPM, "Idiosyncratic risk (CAPM)" | **indirect** | none that matters: it is our definition | **B** |

- **LOWVOL.** The first look at the 2021 paper did not see it. The name entered
  the list later, by v1.3.0 (August 2023), in place of IdioRisk. Its written
  definition there still speaks of CAPM residuals; the code
  (`ZZ0_RealizedVol_IdioVol3F_ReturnSkew3F.py`) takes the plain standard
  deviation of the daily returns.
- **LOWIVOL.** The clear ones are IdioVol3F (three factors, one month) and
  IdioVolAHT (the market alone, one year). Ours is the market alone over one
  month, which the list has under its own name and does not call a predictor.
  RESMOM is tier B for the same change, SPY in place of three factors.
- **Hou, Xue and Zhang disagree** on LOWVOL (Tv, one month: t 1.18), HIGH52 (t
  0.38) and LOWIVOL (Ivc, t 1.52). They agree on SEASON (t 3.43) and INDMOM (t
  2.86). REVIND is not among the rows read.

## References, prior evidence and why each might add something

"With momentum" is the median rank correlation with the engine's own 12-1 month
momentum, one of the four controls, in the S&P 500. HXZ is Hou, Xue and Zhang
(2020), value-weighted with NYSE breakpoints, a month's hold: the published
setting nearest to large caps.

1. **REV1M.** Jegadeesh (1990). A clear predictor in Chen and Zimmermann
   (2022). Weak in large stocks: HXZ 0.27% a month, t 1.40. Fails after costs
   (Novy-Marx and Velikov 2016). *Adds*: momentum skips the latest month by
   design, so no control reads it. With momentum -0.03.
2. **LOWVOL.** Baker, Bradley and Wurgler (2011); one year of daily returns as
   in Novy-Marx (2016). The published effect is mostly about risk: low less
   high earns 0.35% a month before adjusting for risk (t 1.25) and 0.80% after
   (t 3.70). The harness ranks plain returns. MSCI's US minimum volatility
   index trailed the market in 10 of the 14 years to 2025. *Adds*: nothing in
   the controls measures risk. With momentum +0.16. Novy-Marx says
   profitability and value explain it, and both are controls.
3. **SEASON.** Heston and Sadka (2008). HXZ 0.67% a month, t 3.43: among the
   strongest price signals there. *Adds*: it reads one month a year back.
   **Close to momentum in one way**: that month is one of the eleven that
   12-1 momentum adds up. With momentum +0.30.
4. **HIGH52.** George and Hwang (2004). A "likely" predictor in Chen and
   Zimmermann. HXZ 0.13% a month, t 0.38. *Adds*: little is expected. **A
   relative of momentum**: +0.63.
5. **REVIND.** Hameed and Mian (2015); Da, Liu and Schaumburg (2014). They find
   reversal inside an industry larger than the plain kind, and present in
   large, liquid stocks. *Why both it and REV1M*: they answer different
   questions (does last month's loser recover; does it recover against its own
   industry), and the papers say the second is the one that lasts in large
   stocks. With REV1M +0.84.
6. **INDMOM.** Moskowitz and Grinblatt (1999). HXZ 0.68% a month, t 2.86. The
   papers weight an industry's names by size and use 20 to 49 industries.
   *Adds*: it scores the industry, not the stock. **A form of momentum**:
   +0.35. **Its top fifth can be cut by ticker** (the owner, 23 Dec 2026): a whole
   industry has one value, and the harness orders equal values by name, so an
   industry that straddles the edge of a fifth is split by the alphabet. Its
   quintile, top fifth and turnover rows are read with that in mind.
7. **GOLDEN.** The popular rule, and the live bot's. Avramov, Kaplanski and
   Subrahmanyam (2021) find that a 21/200-day distance predicts across US
   stocks, beyond momentum, in 2001 to 2015 too (t 2.80 in the 2018 draft). It
   is tier B because that is one paper, on other averages. *Adds*: **a relative
   of momentum**, +0.76, so the incremental row matters most.
8. **RSI.** Popular rule: buy the oversold. No peer-reviewed test across large
   US stocks was found. *Adds*: no control reads the latest month. But it is
   close to REV1M: +0.85.
9. **MACD.** Popular rule: buy when the line is above its signal. In the 2018
   draft of the paper at 7 it adds nothing (t 1.63 over 1977 to 2015, -0.39 in
   2001 to 2015). *Adds*: it follows the last few weeks where RSI and BOLL bet
   against them (-0.51 and -0.72), so they cannot all be right.
10. **BOLL.** Popular rule: buy at the lower band. No peer-reviewed test across
    large US stocks was found. *Adds*: as RSI.
11. **LOWIVOL.** Ang, Hodrick, Xing and Zhang (2006), against the market alone
    as in HXZ: 0.48% a month, t 1.52. HXZ and Bali and Cakici (2008) call it
    fragile. *Adds*: last month's own noise. With LOWVOL +0.61.
12. **STEADY.** Our own reading of Da, Gurun and Warachka (2014), who find
    momentum much stronger when it came in many small steps. They test it only
    together with momentum, so it is tier B. *Adds*: how a year's return came,
    not how big it was. **A relative of momentum**: +0.64.
13. **RESMOM.** Blitz, Huij and Martens (2011). HXZ 0.61% a month, t 3.72, on
    three Fama-French factors. Ours takes out SPY alone, because the day each
    factor value became public is not in the lab. That is our change, so tier
    B. **A form of momentum**: +0.78.

**What is already known about momentum here.** The score's own momentum factor
has been measured: S&P 500 -0.0230 (t -0.91) in 2016 to 2021 and +0.0262 (t
0.94) in 2021 to 2026; S&P 400 -0.0236 (t -1.05) and +0.0141 (t 0.61)
(registry `ws-00.yaml`, WS00-H2016 and WS00-F1). Entries 3, 4, 6, 7, 12 and 13
are close enough to it that this goes in their prior evidence.

## How big an effect could be seen

From the recorded figures, the monthly rank IC of the score varies by about
0.12 (0.0274, t 1.80, 60 months) and momentum's by about 0.22 (0.0262, t 0.94).
On 99 months a t of 2 then needs a mean IC of about 0.024 for a signal as calm
as the score, and 0.043 for one as jumpy as momentum. The papers' effects in
large stocks are mostly smaller. **"Not shown" is the likeliest result for most
of this list.**

## Corrections (23 Dec 2026, after the red team's review)

Added after the 13 were run. Nothing above is changed. The papers' own words are
in `research/literature/ws-06-papers-reopened.md`.

- **MACD (9).** The draft's MACD is the signal line, not divided by price: another
  quantity than ours. Its t of 1.63 is not about this rule. No paper read tests it.
- **LOWVOL (2).** Novy-Marx needs size as well as profitability and value to
  explain the effect, and size is not a control here.
- **How big an effect could be seen.** The entries' own months give higher figures
  than the estimate above: `research/findings/ws_06.md`, "Risks to these
  conclusions".
- **The details of the definitions** (n - 1 or n, 253 closes, how the RSI and the
  MACD are started, 231 steps) were fixed by the code of `candidate_shapes.py`, not
  by the table's one line each.

## Left off, and why

*From Section 7*

| Idea | Why not |
|---|---|
| 12-1 month momentum | It is a control, already measured in both periods. Its incremental IC is nothing by construction |
| Low beta, betting against beta | The papers find no gap in plain returns: HXZ 0.02% (t 0.06), and 0.22% (t 0.66) for the Frazzini-Pedersen beta. Its ranks agree 0.725 with LOWVOL's. The Frazzini-Pedersen beta needs five years |
| Momentum crashes | Turning momentum up or down over time changes no ranking inside a month, so the harness cannot see it. It belongs with WS-12 or WS-15 |

*From the papers*

| Idea | Why not |
|---|---|
| The 21/200-day distance | Ranks 0.95 with GOLDEN; left off by the rule committed before the measurement (0.90) |
| Momentum over months 12 to 7; 6-month momentum | Momentum with another window |
| The trend factor (Han, Zhou and Zhu 2016) | Needs 1,000 days and fitted weights |
| Long-term reversal | Loses 37 to 61 months; the value control covers much of it |
| The same month over years 2 to 5 | Loses 61 months |
| The largest daily return (MAX) | HXZ t 1.27; LOWIVOL is its near twin |
| Downside beta, coskewness, skewness, share price | HXZ t 0.51, 0.93, 1.90 and 0.07 |
| Salience | A recent paper is reported to find it gone since 2000. Not read |
| Overnight against daytime returns | Needs opening prices: a request |
| Short-term momentum in heavily traded stocks | Needs daily volume, which a feature is not handed: a request |

*Our own ideas* (STEADY is the one kept)

| Idea | Why not |
|---|---|
| Last month's volatility over the year's | No paper gives it a direction |
| Momentum over volatility | A mix of a control and LOWVOL |
| Distance above the 52-week low | Momentum and volatility again |
| Days since the 52-week high | Near HIGH52; next if HIGH52 shows something |
| Reversal only after the market fell | Too few such months |
| Reversal among calm stocks only | A slice of REV1M |
| Deepest fall of the year | Near HIGH52 and LOWVOL |
| Correlation with SPY | Near low beta |
| Last month's return without its largest day | A variant of REV1M |
| Up days less down days in the last month | A variant of REV1M |
| 52-week high against the industry's | A variant of HIGH52 |
| A vote of the four technicals | A mix of four entries, two of which bet against a third |
| Size of up moves against down moves | Skewness, which the papers find weak |

## Which goes first: WS06-REV1M

- One line of arithmetic on closes the lab has. No SPY, no SIC code.
- It loses 2 months of 101, where LOWVOL loses 13.
- It is not a form of momentum (-0.03), so the incremental row says something.
- It is hard on the lab's costs: at 79% replaced a month, about 1.9% a year in
  the S&P 500 and 3.8% in the S&P 400, by the harness's rule. A pass on the
  rank IC would still not make it something to trade.

**One thing to know before it runs.** Every report has a sector-neutral row.
REV1M's will be close to what REVIND asks (sectors there, two-digit SIC codes
here). So REVIND's definition is fixed in this file before REV1M is run, and it
is to be registered whatever that row says.
