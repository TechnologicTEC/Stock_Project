# The sample of 60 figures, held to the filings on disk

**What was done.** Each of the 60 figures in `results/sample_drawn.json` was looked for in the annual report it is said to come
from: the line, the column of its period end, the number printed and the scale the page states. The rule is the docstring of
`sample_to_filings.py`, "HOW EACH IS HELD". Code only turned the pages into plain lines and pointed at places; every verdict was
read. No source was called, no price or return was read.

| Count | |
|---|---|
| EQUAL | 52 |
| NOT EQUAL | 0 |
| NOT CHECKED | 8 |
| Of the 52 equal: the line means what the item's name says | 50 |
| Of the 52 equal: it does not | 2 (n 17 and n 18) |

**49 of the 52 were read in the financial statement itself.** Three were read elsewhere in the same report: n 30 and n 51 in the
five-year table of Item 6, because the file ends before the statements, and n 47 in the debt note, because the balance sheet
prints that debt together with capital leases. A stricter reader would count those three as not checked: 49 equal, 11 not checked.

**None of the 60 is a figure made as "A less B"**, so no subtraction was tested.

How to read the table. "As printed" is in the page's own scale: m = millions, th = thousands. "Year before" gives the lab's
figure, then what this report prints for the prior period end, then the year-before report where it is on disk ("own report"). "-" = that report is not on disk. Labels with inline tags in the file are marked (t): there the tag was read as well as the label.

| n | Item | Company no. | Period end | Lab's figure | As printed | Label as printed | Verdict | Meaning | Year before: lab / this report / own report |
|---|---|---|---|---|---|---|---|---|---|
| 1 | gross_profit | 895655 | 2015-12-31 | 2,691.9m | 2,691.9 m | Gross profit | EQUAL | As named: net sales less cost of sales | 2,632.9m / same / same |
| 2 | assets | 1053112 | 2015-12-31 | 6,867.293m | 6,867,293 th | (no label: the unlabelled total of the assets page; equal to the total of liabilities and deficiency) | EQUAL | As named | 6,765.171m / same / same (Item 6; its balance sheet is cut off) |
| 3 | equity | 1124198 | 2016-12-31 | 3,125.191m | 3,125,191 th | Total shareholders' equity | EQUAL | As named: the parent's (noncontrolling 117,640 th is below it) | 2,997.347m / same / - |
| 4 | net_income | 794367 | 2019-02-02 | 1,108m | 1,108 m | Net income attributable to Macy's, Inc. shareholders | EQUAL | As named: the parent's | 1,547m / **1,566 m, differs** / same (1,547) |
| 5 | operating_cash_flow | 1594686 | 2017-12-31 | 327.512m | 327,512 th | Net cash provided by operating activities | EQUAL | As named | 289.798m / same / - |
| 6 | inventory | 794367 | 2018-02-03 | 5,178m | 5,178 m | Merchandise inventories | EQUAL | As named | 5,399m / same / same |
| 7 | cash | 6769 | 2020-12-31 | 262m | 262 m | Cash and cash equivalents ($24 and $6 related to Altus VIE) (t) | EQUAL | As named; no restricted cash is named; 24 m belongs to a consolidated variable interest entity | 247m / same / - |
| 8 | short_term_investments | 1666700 | 2017-12-31 | 956m | 956 m | Marketable securities (under current assets) | EQUAL | As named | 0 / same (a dash) / - |
| 9 | current_assets | 1089819 | 2015-12-31 | 448.859m | 448,859 th | Total current assets | EQUAL | As named | 500.604m / same / same |
| 10 | current_liabilities | 813828 | 2020-12-31 | 8,296m | 8,296 m | Total current liabilities (t) | EQUAL | As named; includes 480 m of discontinued operations | 9,048m / same / - |
| 11 | depreciation | 1624899 | 2018-03-31 | 178.332m | 178,332 th | Depreciation, depletion, and amortization | EQUAL | As named: one line of the cash flow statement | 188.142m / same / - |
| 12 | minority_interest | 19612 | 2019-12-31 | 20.226m | not found | - | NOT CHECKED | Not read | 18.459m / not read / not in the part on disk |
| 13 | long_term_debt | 36047 | 2018-12-31 | 1,752.241m | 1,752,241 th | Long-term debt, net of current | EQUAL | As named: net of issuance costs | 1,683.524m / same / same |
| 14 | debt_due_in_a_year | 1666700 | 2018-12-31 | 637m | 637 m | Long-term debt due within one year | EQUAL | As named; the tag takes in capital leases (the report counts 486 m of them in its long-term debt obligations, all years). Notes payable of 2,165 m are a separate line | 2,067m / same / same |
| 15 | short_term_borrowings | 4281 | 2015-12-31 | 38m | 38 m | Short-term borrowings (K & X) | EQUAL | As named; 32 m of it is accounts payable settlement arrangements | 54m / same / same |
| 16 | current_debt_all | 945841 | 2019-12-31 | 11.745m | 11,745 th | Short-term borrowings and current portion of long-term debt (t) | EQUAL | As named (on the balance sheet the line carries the company's own tag; the lab's tag is on the same line in the debt note) | 9.168m / same / same |
| 17 | long_term_debt_total | 1594686 | 2017-12-31 | 1,157.082m | 1,157,082 th | Mortgage notes payable | EQUAL | **Not as named: mortgages only** (see below) | 1,618.080m / same / - |
| 18 | gross_profit | 878560 | 2016-12-31 | 1,390.630m | 1,390,630 th | Gross margin | EQUAL | **Not wholly as named: homebuilding only** (see below) | 776.471m / same / - |
| 19 | assets | 1622536 | 2015-12-31 | 12,826m | 12,826 m | Total Assets | EQUAL | As named | 10,760m / same / - |
| 20 | equity | 356028 | 2018-03-31 | 5,895m | 5,895 m | Total stockholders' equity | EQUAL | As named: the parent's; no noncontrolling line is printed | 5,689m / same / - |
| 21 | net_income | 1624899 | 2018-03-31 | 290.915m | 290,915 th | Net income attributable to shareholders | EQUAL | As named: the parent's (with noncontrolling 291,622 th) | 109.965m / same / - |
| 22 | operating_cash_flow | 1707092 | 2017-12-31 | 389m | 389 m | Net cash provided by operating activities | EQUAL | As named | 372m / same / - |
| 23 | inventory | 1993004 (and 73088 to 2023-10-01) | 2023-12-31 | 114.539m | 114,539 th | Inventories (t) | EQUAL | As named | 107.359m / same / same (report of 73088) |
| 24 | cash | 1478242 | 2017-12-31 | 959m | 959 m | Cash and cash equivalents | EQUAL | As named; no restricted cash is named | 1,198m / same / same |
| 25 | short_term_investments | 1594109 | 2020-12-31 | 53.126m | 53,126 th | Short-term investments (t) | EQUAL | As named | 49.275m / same / same |
| 26 | current_assets | 36047 | 2020-12-31 | 755.835m | 755,835 th | Total current assets (t) | EQUAL | As named; includes 202,417 th of discontinued operations | 446.549m / **606,936 th, differs** / same (446,549 th) |
| 27 | current_liabilities | 1308161 | 2018-06-30 | 8,244m | not found | - | NOT CHECKED | Not read | 7,238m / not read / - |
| 28 | depreciation | 1623613 | 2015-12-31 | 1,032.1m | 1,032.1 m | Depreciation and amortization | EQUAL | As named: one line of the cash flow statement | 566.6m / same / same (report of the predecessor, 69499) |
| 29 | minority_interest | 794367 | 2018-02-03 | -12m | (12) m | Noncontrolling interest | EQUAL | As named, and below zero in the filing too | -1m / same / same |
| 30 | long_term_debt | 1047122 | 2018-12-31 | 4,755m | 4,755 m | Long-term debt (Item 6, five-year summary) | EQUAL | As named: the summary gives short-term items inside current liabilities | 4,750m / same / same (balance sheet) |
| 31 | debt_due_in_a_year | 701221 | 2017-12-31 | 131m | not found | - | NOT CHECKED | Not read | 250m / not read / - |
| 32 | short_term_borrowings | 29915 | 2018-12-31 | 305m | 305 m | Notes payable | EQUAL | As named: commercial paper 10, notes to banks and other lenders 295 | 484m / same / - |
| 33 | current_debt_all | 1707092 | 2019-12-31 | 40m | 40 m | Short-term debt (Note 12) (t) | EQUAL | As named: the current portion of all debt; the total it is part of takes in finance leases and other (16 m in all) | 43m / same / same |
| 34 | long_term_debt_total | 858339 | 2018-12-31 | 8,965m | no such line | - | NOT CHECKED | Not read; two printed lines add up to it | 8,913m / as for this year / as for this year |
| 35 | gross_profit | 929940 | 2021-06-30 | 649.225m | 649,225 th | Gross profit (t) | EQUAL | As named | 537.110m / same / same |
| 36 | assets | 36047 | 2015-12-31 | 3,701.050m | 3,701,050 th | Total assets | EQUAL | As named | 3,516.362m / same / same |
| 37 | equity | 1451505 | 2019-12-31 | 11,862m | 11,862 m | Total controlling interest shareholders' equity (t) | EQUAL | As named: the parent's (total equity is 11,867 m) | 13,107m / same / - |
| 38 | net_income | 858339 | 2019-12-31 | -1,195m | (1,195) m | Net income/(loss) attributable to Caesars (t) | EQUAL | As named: the parent's (with noncontrolling (1,198) m) | 303m / same / same |
| 39 | operating_cash_flow | 97210 | 2019-12-31 | 578.750m | 578,750 th | Net cash provided by operating activities (t) | EQUAL | As named | 476.881m / same / - |
| 40 | inventory | 884905 | 2017-12-31 | 614m | 614 m | Inventories | EQUAL | As named | 550m / same / - |
| 41 | cash | 36047 | 2019-12-31 | 105.185m | 105,185 th | Cash and cash equivalents (t) | EQUAL | As named: restricted cash is kept apart (10,325 th and 192 th in other lines) | 85.271m / same / same |
| 42 | short_term_investments | 1370637 | 2019-12-31 | 373.959m | 373,959 th | Short-term investments (t) | EQUAL | As named | 257.302m / same / - |
| 43 | current_assets | 36047 | 2015-12-31 | 542.266m | 542,266 th | Total current assets | EQUAL | As named; includes 681 th of discontinued operations | 500.625m / same / same |
| 44 | current_liabilities | 1707092 | 2018-12-31 | 1,377m | 1,377 m | Total current liabilities | EQUAL | As named | 1,396m / same / same |
| 45 | depreciation | 63276 | 2016-12-31 | 262.340m | no such line | - | NOT CHECKED | Not read; two printed lines add up to it | 265.427m / as for this year / - |
| 46 | minority_interest | 1707092 | 2017-12-31 | 164m | 164 m | Noncontrolling interest | EQUAL | As named | 156m / same / - |
| 47 | long_term_debt | 30554 | 2016-12-31 | 8,098m | 8,098 m | (no label: the subtotal in the debt note after "Less short-term portion of long-term debt" and "Less debt issuance costs") | EQUAL | As named, without capital leases. The balance sheet's own line, "Long-term borrowings and capital lease obligations", is 8,107 m | 7,630m / same / - |
| 48 | debt_due_in_a_year | 813828 | 2024-12-31 | 0 | a dash, m | Debt (under current liabilities) (t) | EQUAL | As named: "current portion of long-term debt" in the debt table, finance leases included | 1m / same / - |
| 49 | short_term_borrowings | 814184 | 2015-12-31 | 5.381m | not found | - | NOT CHECKED | Not read | 4.425m / not read / same (4,425 th) |
| 50 | current_debt_all | 1135152 | 2015-12-31 | 21.9m | 21.9 m | Short-term debt and current portion of long-term debt (Note 10) | EQUAL | As named; includes 0.4 m of capital leases | 11.7m / same / same |
| 51 | long_term_debt_total | 945394 | 2015-12-31 | 3,287.473m | 3,287,473 th | Debt, net of discounts (Item 6, selected data) | EQUAL | As named, as far as the label goes: all debt. What it is made of is not in the part on disk | 2,838.613m / same / same (Item 6) |
| 52 | gross_profit | 945841 | 2016-12-31 | 741.087m | 741,087 th | Gross profit | EQUAL | As named | 675.644m / same / - |
| 53 | assets | 1056239 | 2015-12-31 | 12,085m | 12,085 m | Total assets | EQUAL | As named | 13,836m / **13,715 m, differs** / same (13,836) |
| 54 | equity | 36047 | 2017-12-31 | 1,007.876m | 1,007,876 th | Total CoreLogic stockholders' equity | EQUAL | As named: the parent's; no noncontrolling line is printed | 1,002.984m / same / same |
| 55 | net_income | 929940 | 2021-06-30 | 319.803m | 319,803 th | Net income (t) | EQUAL | As named; no noncontrolling line is printed | 229.671m / same / same |
| 56 | operating_cash_flow | 19612 | 2018-12-31 | 324.401m | not found | - | NOT CHECKED | Not read | 275.009m / not read / not in the part on disk |
| 57 | inventory | 9892 | 2016-12-31 | 483.0m | 483,000 th | Inventories | EQUAL | As named | 413.7m / same / - |
| 58 | cash | 9892 | 2016-12-31 | 905.0m | 905,000 th | Cash and cash equivalents | EQUAL | As named: restricted cash (201,500 th) is its own line | 950.5m / same / - |
| 59 | short_term_investments | 1590895 | 2018-12-31 | 16.957m | not found | - | NOT CHECKED | Not read | 17.631m / not read / not in the part on disk |
| 60 | current_assets | 1434729 | 2016-12-31 | 813.018m | 813,018 th | Total current assets | EQUAL | As named | 843.928m / same / - |

## NOT EQUAL

None.

## NOT CHECKED: 8

**The file on disk ends before the page that holds the line (6).**

- n 12 (19612, 2019): ends in the loan tables of Item 7. Only average balances of the noncontrolling interest are printed (25,834 th for 2019), which is another figure.
- n 27 (1308161, 2018): ends in the statement of comprehensive income, before the balance sheet.
- n 31 (701221, 2017): the balance sheet is there and prints one line, "Short-term debt", 240 m. The split that would show 131 m is in a note past the cut. Where 131 is printed in the file it is something else.
- n 49 (814184, 2015): ends in Item 7. Only average short-term borrowings are printed.
- n 56 (19612, 2018): ends in Item 7, before the cash flow statement.
- n 59 (1590895, 2018): ends in Item 7, before the balance sheet.

**The statements are there, and no single line prints the figure (2).** In both, two printed lines add up to it exactly. That supports the figure, and it is not the same as finding the line.

- n 34 (858339, 2018): "Current portion of long-term debt" 164 and "Long-term debt" 8,801 make 8,965 m. The year before, 64 and 8,849 make 8,913 m.
- n 45 (63276, 2016): "Depreciation" 235,797 and "Amortization" 26,543 make 262,340 th. The year before, 233,025 and 32,402 make 265,427 th.

## Lines that do not mean what the item's name says: 2

- **n 17, long_term_debt_total (1594686, 2017).** The figure is the line "Mortgage notes payable", 1,157,082 th. The same balance sheet has "Notes payable" 979,372, "Unsecured term loans" 606,695 and "Revolving credit facility" 154,460. All four make 2,897,609 th, which the report's Item 6 prints as "Mortgages and other debt". So the lab's figure is 40% of the company's debt. The change is wrong as well: mortgages fell 28% in the year (from 1,618,080), all debt fell 17% (from 3,506,404). The number is what the company tagged; the tag does not mean all debt here.
- **n 18, gross_profit (878560, 2016).** The "Gross margin" line is inside the homebuilding section: homebuilding revenues less homebuilding cost of sales. The financial services segment (revenues 88,695 th, expenses 49,081 th) is outside it. The effect is small beside 1,390,630 th; a ratio to the company's total revenue would mix two scopes.

**As named, with something a reader should know.** Leases are inside some debt figures (n 14, 33, 48, 50) and outside another (n 47). Current totals can hold discontinued operations (n 10, 26, 43). Equity and net income are the parent's in every one of the seven that carry those items (n 3, 4, 20, 21, 37, 38, 54) and in n 55, which prints no noncontrolling line.

## The year before

- **In the same report:** read for all 52 equal figures. 49 are the lab's figure. 3 differ. The other 8 were not read there as a line.
- **In the year-before report:** read for 29, and all 29 are the lab's figure. That is 27 of the lab's own set of filings (n 23's is the predecessor in the set), n 28's from a predecessor's number, and n 49's, whose own year is not checked. For 4 more a report is on disk but does not print the line (n 12, 34, 56, 59). For 27 none is on disk.

The three that differ. In each the lab holds the value first filed, as its rule says, and the company later restated it. The number is right. The change from it to this year's figure mixes two bases:

| n | Lab's year before | Restated in this report | Why, as the report says | Change on the lab's figures | Change like for like |
|---|---|---|---|---|---|
| 26 | 446.549m | 606.936m | The 2019 column now holds 201,986 th of current assets of discontinued operations, moved out of other lines | +69% | +25% |
| 53 | 13,836m | 13,715m | A new rule on deferred taxes, applied to the past as well | -12.7% | -11.9% |
| 4 | 1,547m | 1,566m | New revenue rules, applied to the past as well | -28.4% | -29.2% |

## One thing seen on the way: company number 19612 changes company

The 2019 report of 19612 (n 12) says the merger of 1 August 2019 was a reverse merger: the figures before that day are those of the company that was 814184, not of the company that filed as 19612 until then. The 2018 report of 19612 (n 56) prints total assets of 21,498,341 th for 2018; the 2019 report prints 23,699,612 th for the same day, which is 814184's figure. So where the lab keeps the first-filed value, a figure for 2019 under 19612 may be set beside a year before that belongs to the other company. n 12's own year before (18.459m) could not be placed. Whether the tables do this for any item was not checked here.

## What was not checked

- Whether SEC's data holds another tag that would have served better, beyond what the page itself shows.
- The full make-up of n 51's debt, and the current part inside n 14 that is leases.
- Quarterly reports: none is on disk, so nothing built from quarters is in this sample.
- The sample covers only companies with a report on disk, and some come up often (36047 six times, 1707092 four, 794367 three), so its share of equal figures is not an estimate for the whole table.
