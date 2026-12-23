# WS-06: papers read beyond the literature report

Read 23 Dec 2026. These add to `research/literature/ws-06-price.md`. Each says
what was read. A paper opened as a PDF was searched for the passages below, not
read from end to end.

## Hou, Xue and Zhang (2020), Replicating Anomalies, *RFS* 33(5)

Read: the authors' PDF (global-q.org), Table 3 and Appendix A. High less low
decile, value-weighted, NYSE breakpoints, one-month hold, % a month and |t|.

| Signal | Return | \|t\| | Definition |
|---|---|---|---|
| Last month's return (Srev) | -0.27 | 1.40 | A.6.26 |
| Volatility from CAPM residuals, last month (Ivc) | -0.48 | 1.52 | daily, 15 days or more |
| Volatility from three-factor residuals (Ivff) | -0.52 | 1.71 | A.6.2 |
| Total volatility, last month (Tv) | -0.39 | 1.18 | A.6.6 |
| Market beta, 60 months | 0.02 | 0.06 | A.6.8 |
| Frazzini-Pedersen beta | -0.22 | 0.66 | A.6.9 |
| Downside beta | -0.15 | 0.51 | A.6.27 |
| Largest daily return (Mdr) | -0.36 | 1.27 | A.6.18 |
| 52-week high | 0.13 | 0.38 | A.1.11, daily closes |
| Residual momentum, 11 months | 0.61 | 3.72 | A.1.13, 36-month regressions |
| Industry momentum, 6 months | 0.68 | 2.86 | A.1.6, no month skipped |
| Same month last year (Ra1) | 0.67 | 3.43 | A.5.51, the return of month t-12 |
| Same month, years 2 to 5 | 0.69 | 4.11 | A.5.51 |
| Price momentum, 11 months | 1.16 | 3.99 | |
| Total skewness | 0.20 | 1.90 | A.6.19 |
| Coskewness | -0.11 | 0.93 | A.6.23 |
| Share price | -0.02 | 0.07 | A.6.15 |

The literature report has the first, the volatility rows and MAX. It does not
have the seasonality, industry and residual momentum rows, which are the
stronger ones.

## Avramov, Kaplanski and Subrahmanyam (2021), Moving average distance as a predictor of equity returns, *Review of Financial Economics* 39(2):127-145

DOI 10.1002/rfe.1118, checked. Read: the October 2018 draft (SSRN 3111334, the
UCLA copy), under an earlier title. The published version was not opened.

- MAD is the 21-day average of adjusted prices over the 200-day one. Short
  averages of 5 to 35 days and a long one of 250 give similar results (its
  footnote 6).
- US stocks above $5, June 1977 to October 2015.
- Next month's return rises from 0.84% in the lowest tenth to 1.92% in the
  highest (t 3.62). With controls, t 5.80; in 2001 to 2015, t 2.80, where
  momentum, the 52-week high and the trend factor have t 0.70, -1.26 and 0.45.
- MACD, as a control for next month's return: t 1.63; in 2001 to 2015, -0.39
  (Appendix B). The draft's MACD is the signal line, the nine-day average of the
  difference between the 26-day and 12-day averages, not divided by price (its
  Appendix A). WS06-MACD is the line less its signal line, over price. So these
  t's are about another quantity, and say nothing of the rule tested here
  (corrected 24 Dec 2026; `ws-06-papers-reopened.md`).
- No result for large stocks alone was found in the parts searched.

**This changes a line of the literature report**, which says no paper found
bears on moving averages for ranking large stocks. This one bears on US stocks
in general.

## Da, Gurun and Warachka (2014), Frog in the Pan, *RFS* 27(7):2171-2218

DOI 10.1093/rfs/hhu003, checked. Read: the February 2014 advance version.

- ID = sign(past return) x (share of down days - share of up days), over the
  twelve months before, the latest skipped.
- Six-month momentum profit falls from 5.94% where the past return came in many
  small steps to -2.07% where it came in a few large ones; the difference is
  8.01% (t 8.54), after 1927.
- Among large stocks after 1980 the gap is 4.92%, among small ones 7.17%.
- ID is tested together with the past return. WS06-STEADY (up share less down
  share) is our own way to put the two in one number.

## Novy-Marx (2016), Understanding Defensive Equity, working paper

Read: the author's PDF of March 2016, Tables 1 and 2. Volatility and beta from
one year of daily returns; quintiles, value-weighted, 1968 to 2015.

- Low less high volatility: 0.35% a month (t 1.25); against the market 0.80%
  (t 3.70); three factors 0.68% (t 4.46).
- Low less high beta: 0.09% (t 0.39); against the market 0.52% (t 3.10).
- It says size, profitability and value explain what is left.

## Chen and Zimmermann (2022), Open Source Cross-Sectional Asset Pricing

Read first: the Federal Reserve working paper 2021-037. Short-term reversal and
return seasonality are in its table of clear predictors; the 52-week high and
the CAPM beta are "likely". Its table of figures came out of the PDF with rows
out of line, so none of its t-statistics is quoted.

**Corrected 23 Dec 2026. The 2021 paper is not the list as it stands.** The
list is the table `SignalDoc.csv` in the authors' own repository
(github.com/OpenSourceAP/CrossSection). It has a name WS-06 did not find in
the paper, RealizedVol, and its column "Predictability in OP" holds the rating.
Read again for this note: release v2.1.0, 331 signals, SHA-256 begins
`0ceb11020c2138c2`.

| Signal | Rating | Its written definition | Window |
|---|---|---|---|
| STreversal | `1_clear` | last month's return | a month |
| MomSeasonShort | `1_clear` | the same month's return the year before | a month |
| IndMom | `1_clear` | six-month return of the two-digit industry, by size | six months |
| High52 | `2_likely` | price over the highest of the last 12 months | a year |
| RealizedVol | `1_clear` | "residuals from CAPM regressions" | a month of days |
| IdioVol3F | `1_clear` | residuals from three factors | a month of days |
| IdioVolAHT | `1_clear` | residuals from CAPM | a year of days |
| IdioVolCAPM | `indirect` | residuals from CAPM | a month of days |

- **RealizedVol's words and code differ.** The words are IdioVolCAPM's, about
  residuals. The code (`ZZ0_RealizedVol_IdioVol3F_ReturnSkew3F.py`) takes the
  plain standard deviation of the daily returns: total volatility. The code
  decides (`research/RULES.md`, "How a tier is read off the list").
- **A year of days for total volatility** is Novy-Marx's (2016) window, above.
  WS06-LOWVOL reads that window and cites him in its entry, so it stays tier A.
- **The market alone over a month of days** is IdioVolCAPM, which is rated
  neither clear nor likely. So WS06-LOWIVOL is tier B.

## Read in abstract only

- Hameed and Mian (2015), Industries and Stock Return Reversals, *JFQA*
  50(1-2):89-117. DOI 10.1017/s0022109014000404, checked. Monthly reversal
  inside industries is larger than the plain kind and is there in large and
  liquid stocks. Its industry groups were not seen: ours are two-digit SIC
  codes, our choice.
- Heston and Sadka (2008), *JFE*, DOI 10.1016/j.jfineco.2007.02.003, checked.
  The definition used is Hou, Xue and Zhang's reading of it.
- Han, Zhou and Zhu (2016), *JFE*, DOI 10.1016/j.jfineco.2016.01.029, checked.
- Medhat and Schmeling (2022), Short-term Momentum, *RFS* 35(3): reversal is in
  thinly traded stocks, and heavily traded ones carry on.

## Could not be opened

- Moskowitz and Grinblatt (1999): the literature report's Wharton link now goes
  to a page that is not there. So its table of 20 industries is not used.
- Hameed and Mian's working paper: not there (404).
- S&P's low volatility index method: refused.
- No peer-reviewed test of RSI or Bollinger bands across large US stocks was
  found in two searches. That is not proof there is none.
