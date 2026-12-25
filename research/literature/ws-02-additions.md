# WS-02: notes added to the literature report

Written 24 Dec 2026. The report is `research/literature/ws-02-quality.md`. This adds what it does
not have: the ratings in Chen and Zimmermann's list, two papers' own definitions, and one table
of published results for every idea measured.

## 1. Chen and Zimmermann's list

`SignalDoc.csv`, repository OpenSourceAP/CrossSection, release v2.1.0, SHA-256 begins
`0ceb11020c2138c2`: the same file WS-06 used. The column is "Predictability in OP". The code read
is `Signals/pyCode/Predictors/` and `Placebos/` of the same release.

| Name there | What it is | Rating | What the code does that the words do not say |
|---|---|---|---|
| GP | gross profit / assets, Novy-Marx 2013 | clear | Drops SIC 6000 to 6999, as the words say |
| CBOperProf | cash-based operating profitability, Ball and others 2016 | clear | Reads every missing line as zero, sales and overheads too |
| Accruals | Sloan 1996, from the balance sheet | clear | Reads missing taxes payable as zero. The words leave out depreciation; the code takes it off |
| PctAcc | percent operating accruals, Hafzalla and others 2011 | clear | The same as the words |
| PctTotAcc | percent total accruals, the same paper | clear | The same |
| TotalAccruals | Richardson and others 2005 | clear | From the cash flow statement for every year after 1989 |
| AbnormalAccruals | Xie 2001 | clear | A regression in each year and two-digit SIC code |
| NOA | net operating assets, Hirshleifer and others 2004 | clear | Counts long-term debt only. The paper, as Hou, Xue and Zhang give it, adds debt due within a year |
| ChInv | inventory change / average assets, Thomas and Zhang 2002 | clear | The same |
| ChAssetTurnover | change in asset turnover, Soliman 2008 | clear | Turnover is on two years' average of net operating assets, so three balance sheets |
| Tax | taxable to book income, Lev and Nissim 2004 | clear | A tax rate of 35% from 1993 on, never changed for 2018 |
| PS | Piotroski 2000 | clear | **Only the fifth of stocks with the highest book-to-market.** Its margin test compares one year's profit over two years' sales, so it is not a change in margin |
| MS | Mohanram 2005 | clear | Only the fifth of stocks with the lowest book-to-market |
| roaq | net income of one quarter / assets | clear | Assets three months earlier |
| OPLeverage | (cost of sales + overheads) / assets, Novy-Marx 2011 | clear | Reads missing overheads as zero, as the words say |
| OperProf | Fama and French 2006, over equity | likely | Leaves out the smallest third |
| OperProfRD | operating profit / assets, Ball and others | likely | **The words read missing overheads as zero; the code does not.** Only research is |
| GrSaleToGrInv | sales growth less inventory growth, Abarbanell and Bushee 1998 | likely | Growth on the average of two years; on one year where the second is missing |
| GrSaleToGrOverhead | sales growth less overheads growth | likely | The same |
| DelDRC | change in deferred revenue, Prakash and Sinha 2013 | likely | Drops SIC 6000 to 6999 |
| roic | return on invested capital, Brown and Rowe 2007 | **not** | Cash is taken off invested capital; the words say it is added |
| PM, ChPM, AssetTurnover, RetNOA | margin, its change, turnover, return on operating assets, Soliman 2008 | indirect | The words given for RetNOA are those of PM |
| GrSaleToGrReceivables | sales growth less receivables growth | indirect | The same as GrSaleToGrInv |
| roavol, EarningsPersistence, EarningsSmoothness, AccrualQuality | stability and quality of earnings | indirect | |
| the versions on one quarter (`GPlag_q`, `OperProfRDLagAT_q`, `CBOperProfLagAT_q`, ...) | | indirect | One quarter's flow over assets a quarter earlier |

Not on the list under any name: operating cash flow over assets, a year's change in gross
profitability, quality minus junk.

## 2. Two papers opened for their definitions

**Ball, Gerakos, Linnainmaa and Nikolaev (2016), a working-paper copy**
(ivey.uwo.ca/media/3775325/gerakos.pdf).
- Financial companies are left out.
- Overheads are taken **without** research: the database adds research in, and the paper takes it out
  again. SEC's own line for overheads is the reported one, so nothing is added back to it.
- **There are two versions of the cash-based measure.** The main one takes six changes from the balance
  sheet and reads a missing one as zero. The other, of its Table 3, takes the changes in receivables,
  inventory, and payables with accrued costs from the cash flow statement. In 1988 to 2013,
  without the smallest stocks, its t is 6.48.
- Balance sheet changes are also moved by mergers, the paper says after Hribar and Collins (2002).
- Operating cash flow is another thing: it is after interest and tax.

**Hafzalla, Lundholm and Van Winkle (2011), the working paper** (from the UNSW seminar page).
- Accruals are net income less operating cash flow. Percent accruals divide by the size of net income.
- Financial companies are left out. 81,526 company-years, 1989 to 2008.

**Akbas, Jiang and Koch (2017)**, *The Accounting Review* 92(5), was not opened. From summaries: the trend
is the slope of quarterly gross profit over assets across eight quarters; 1977 to 2012; the
tenth with the highest trend beats the lowest by 0.83% a month; stronger among small stocks.

Checked as real, by title, author and year: Akbas and others 2017, Hirshleifer and others 2004,
Thomas and Zhang 2002, Soliman 2008, Hribar and Collins 2002, Lev and Nissim 2004, Mohanram 2005,
Prakash and Sinha 2013. Abarbanell and Bushee (1998) was found with the title and authors
right and another year (1996) in the index.

## 3. What Hou, Xue and Zhang (2020) find

Top less bottom tenth, % a month, held a year, value-weighted with NYSE breakpoints: the published
setting nearest to large stocks. Financial companies and those with negative equity are left out. The
sign is as they give it: minus means that low values did better.

| Idea | Their name | % a month | t |
|---|---|---|---|
| Cash-based operating profit / assets | Cop | 0.63 | 3.57 |
| Inventory change | Ivc | -0.44 | 3.33 |
| Net operating assets | Noa | -0.44 | 3.25 |
| Percent total accruals | Pta | -0.42 | 3.14 |
| Abnormal accruals | Dac | -0.39 | 2.95 |
| Percent operating accruals | Poa | -0.39 | 2.89 |
| Gross profit / assets | Gpa | 0.37 | 2.63 |
| Operating accruals (from the cash flow statement since 1988) | Oa | -0.27 | 2.19 |
| Operating profit / assets | Opa | 0.41 | 2.09 |
| Total accruals | Ta | -0.22 | 1.63 |
| Sales growth less receivables growth | dSa | 0.18 | 1.47 |
| Operating profit / equity | Ope | 0.27 | 1.34 |
| Piotroski's score | F | 0.29 | 1.11 |
| Taxable to book income | Tbi | 0.14 | 1.06 |
| Sales growth less inventory growth | dSi | 0.10 | 0.74 |
| Sales growth less overheads growth | dSs | -0.02 | 0.10 |

They say that gross profitability is mixed with the investment effect: over assets a year earlier it
falls to 0.16% (t 1.04). The same happens to operating profit (0.20%, t 1.11).
