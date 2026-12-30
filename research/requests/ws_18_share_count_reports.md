# Request: 69 quarterly and annual reports, for WS-18's check of the share counts

**ANSWERED on 28 Dec 2026** (rulings F12 and F14, `research/workstreams/ws_18/LOG.md`): all 69 reports were pulled that night, one call each, and saved whole in `raw/edgar_phase1/filings_read/ws_18_share_counts/`. The forty values were then judged: all forty are right (`results/share_counts_check.json`). The same pull fetched 40 more, for the second check of ruling F13; they are listed in `results/share_counts_second_lacks.json`. What follows is the request as it was made.

Asked for by workstream WS-18 on 28 Dec 2026, under ruling F11. It is needed for registry entry WS18-NSI (little net share issuance over a year), which is not registered yet.

**What is asked for**: 69 reports from SEC, one document each: the main document SEC's filing list names. **69 calls**, if each is fetched by its address:
`https://www.sec.gov/Archives/edgar/data/<company number>/<accession number without dashes>/<main document>`. They are free. Nothing else is asked for: no index page, no data file, no other company.

**Why**: the check counts only if at least fifteen of the twenty values drawn in each index can be held to a filing on disk. **One can in the S&P 500 and three in the S&P 400.** All four are right. The other 36 values rest on these 69
reports: the one that first gave the count now, and the one that first gave the count a year before (38 for the S&P 500, 31 for the S&P 400, none for both). The rule and the draw were committed before this list was made
(`research/workstreams/ws_18/share_counts.py`; `results/share_counts_draw_*.json`; `results/share_counts_check.json`, "missing").

**The day each became public** is its filing day, below. No figure from them goes into any table: they are read by eye, to say whether forty values are right.

**Where they would go**: `raw/edgar_phase1/filings_read/`, or a folder in it, named `CIK<company number>_<accession number>_<main document>`, as the others there. The check finds them by that name. They must be saved whole.

**Until they are read, or a ruling is given, nothing of WS-18 is registered.** The twenty drawn in each index do not change.

The last column is the number of the value in its index's draw.

## S&P 500: 38 reports

| Key | Company number | Form | Filed | Accession number | Main document | Value |
|---|---|---|---|---|---|---|
| CTRA | 0000858470 | 10-Q | 2021-07-30 | 0000858470-21-000049 | cog-20210630.htm | 1 |
| CTRA | 0000858470 | 10-Q | 2022-08-03 | 0000858470-22-000032 | cog-20220630.htm | 1 |
| FIS | 0001136893 | 10-Q | 2018-10-30 | 0001136893-18-000058 | fis-10xq09x30x2018.htm | 20 |
| FIS | 0001136893 | 10-K | 2019-02-21 | 0001136893-19-000008 | a10-k2018.htm | 14 |
| FIS | 0001136893 | 10-Q | 2019-04-30 | 0001136893-19-000024 | fis-10xq03x31x2019.htm | 13 |
| FIS | 0001136893 | 10-Q | 2019-11-05 | 0001136893-19-000192 | fis-10xq09x30x2019.htm | 20 |
| FIS | 0001136893 | 10-K | 2020-02-20 | 0001136893-20-000032 | a10-k2019.htm | 14 |
| FIS | 0001136893 | 10-Q | 2020-05-07 | 0001136893-20-000111 | fis-20200331.htm | 13 |
| GPN | 0001123360 | 10-Q | 2018-10-30 | 0001123360-18-000042 | gpn20180930-10q.htm | 18 |
| GPN | 0001123360 | 10-K | 2019-02-21 | 0001123360-19-000008 | gpn20181231-10k.htm | 17 |
| GPN | 0001123360 | 10-Q | 2019-05-02 | 0001123360-19-000016 | gpn20190331-10q.htm | 16 |
| GPN | 0001123360 | 10-Q | 2019-07-30 | 0001123360-19-000022 | gpn20190630-10q.htm | 12 |
| GPN | 0001123360 | 10-Q | 2019-10-31 | 0001123360-19-000034 | gpn20190930-10q.htm | 18 |
| GPN | 0001123360 | 10-K | 2020-02-21 | 0001123360-20-000009 | gpn20191231-10k.htm | 17 |
| GPN | 0001123360 | 10-Q | 2020-05-06 | 0001123360-20-000020 | gpn20200331-10q.htm | 16 |
| GPN | 0001123360 | 10-Q | 2020-08-03 | 0001123360-20-000028 | gpn20200630-10q.htm | 12 |
| LHX | 0000202058 | 10-K | 2018-08-27 | 0000202058-18-000063 | hrs629201810-k.htm | 15 |
| LHX | 0000202058 | 10-Q | 2018-10-26 | 0000202058-18-000106 | hrsq1fy1910-q.htm | 19 |
| LHX | 0000202058 | 10-K | 2019-08-22 | 0000202058-19-000090 | hrs628201910-k.htm | 15 |
| LHX | 0000202058 | 10-Q | 2019-10-31 | 0000202058-19-000103 | l3harris927201910-qstub.htm | 19 |
| LUMN | 0000018926 | 10-Q | 2016-11-04 | 0000018926-16-000070 | ctl2016093010q.htm | 7 |
| LUMN | 0000018926 | 10-K | 2017-02-23 | 0000018926-17-000013 | ctl2016123110k.htm | 6 |
| LUMN | 0000018926 | 10-Q | 2017-05-05 | 0000018926-17-000023 | ctl2017033110q.htm | 4 |
| LUMN | 0000018926 | 10-Q | 2017-08-07 | 0000018926-17-000055 | ctl2017063010q.htm | 5 |
| LUMN | 0000018926 | 10-Q | 2017-11-09 | 0000018926-17-000074 | ctl2017093010q.htm | 7 |
| LUMN | 0000018926 | 10-K | 2018-03-01 | 0000018926-18-000012 | ctl2017123110k.htm | 6 |
| LUMN | 0000018926 | 10-Q | 2018-05-10 | 0000018926-18-000020 | ctl2018033110q.htm | 4 |
| LUMN | 0000018926 | 10-Q | 2018-08-09 | 0000018926-18-000023 | ctl2018063010q.htm | 5 |
| OKE | 0001039684 | 10-K | 2017-02-28 | 0001039684-17-000019 | oke10-k2016.htm | 10 |
| OKE | 0001039684 | 10-Q | 2017-05-03 | 0001039684-17-000045 | oke-2017331x10q.htm | 9 |
| OKE | 0001039684 | 10-K | 2018-02-27 | 0001039684-18-000021 | oke10-k2017.htm | 10 |
| OKE | 0001039684 | 10-Q | 2018-05-02 | 0001039684-18-000034 | oke-2018331x10q.htm | 9 |
| WAB | 0000943452 | 10-Q | 2018-07-31 | 0001628280-18-009841 | wab-20180630x10q.htm | 8 |
| WAB | 0000943452 | 10-Q | 2018-10-30 | 0001628280-18-013088 | wab-20180930x10q.htm | 3 |
| WAB | 0000943452 | 10-K | 2019-02-27 | 0001628280-19-002095 | wab1231201810k.htm | 2 |
| WAB | 0000943452 | 10-Q | 2019-08-01 | 0001628280-19-009750 | wab-20190630x10q.htm | 8 |
| WAB | 0000943452 | 10-Q | 2019-11-01 | 0001628280-19-013038 | wab-20190930x10q.htm | 3 |
| WAB | 0000943452 | 10-K | 2020-02-24 | 0001628280-20-002098 | wab-20191231.htm | 2 |

## S&P 400: 31 reports

| Key | Company number | Form | Filed | Accession number | Main document | Value |
|---|---|---|---|---|---|---|
| ETRN | 0001747009 | 10-Q | 2020-05-14 | 0001747009-20-000010 | etrn331202010q.htm | 20 |
| ETRN | 0001747009 | 10-Q | 2021-05-04 | 0001747009-21-000011 | etrn-20210331.htm | 20 |
| MDR | 0000708819 | 10-Q | 2017-07-25 | 0001564590-17-013890 | mdr-10q_20170630.htm | 16 |
| MDR | 0000708819 | 10-Q | 2017-11-01 | 0001564590-17-020633 | mdr-10q_20170930.htm | 15 |
| MDR | 0000708819 | 10-Q | 2018-07-31 | 0001564590-18-018118 | mdr-10q_20180630.htm | 16 |
| MDR | 0000708819 | 10-Q | 2018-10-30 | 0001564590-18-025634 | mdr-10q_20180930.htm | 15 |
| MODG | 0000837465 | 10-Q | 2020-05-11 | 0000837465-20-000010 | ely-2020331x10q.htm | 7 |
| MODG | 0000837465 | 10-Q | 2020-08-07 | 0000837465-20-000014 | ely-2020630x10q.htm | 4 |
| MODG | 0000837465 | 10-Q | 2020-11-09 | 0000837465-20-000016 | ely-2020930x10q.htm | 3 |
| MODG | 0000837465 | 10-K | 2021-03-01 | 0000837465-21-000003 | ely-20201231.htm | 6 |
| MODG | 0000837465 | 10-Q | 2021-05-10 | 0000837465-21-000005 | ely-20210331.htm | 7 |
| MODG | 0000837465 | 10-Q | 2021-08-09 | 0000837465-21-000007 | ely-20210630.htm | 4 |
| MODG | 0000837465 | 10-Q | 2021-11-09 | 0000837465-21-000009 | ely-20210930.htm | 3 |
| MODG | 0000837465 | 10-K | 2022-03-01 | 0000837465-22-000005 | ely-20211231.htm | 6, 8 |
| SYNH | 0001610950 | 10-Q | 2016-10-31 | 0001610950-16-000060 | q32016form10-qdocument.htm | 9 |
| SYNH | 0001610950 | 10-K | 2017-02-28 | 0001610950-17-000005 | a2016form10-k.htm | 11 |
| SYNH | 0001610950 | 10-Q | 2017-05-10 | 0001610950-17-000021 | q12017form10-qdocument.htm | 18 |
| SYNH | 0001610950 | 10-Q | 2017-07-27 | 0001610950-17-000037 | q22017form10-qdocument.htm | 19 |
| SYNH | 0001610950 | 10-Q | 2017-11-09 | 0001610950-17-000059 | q32017form10-qdocument.htm | 9 |
| SYNH | 0001610950 | 10-K | 2018-02-28 | 0001610950-18-000006 | a2017form10-k.htm | 11 |
| SYNH | 0001610950 | 10-Q | 2018-05-09 | 0001610950-18-000019 | q12018form10-qdocument.htm | 18 |
| SYNH | 0001610950 | 10-Q | 2018-08-02 | 0001610950-18-000030 | q2_2018form10-qdocument.htm | 19 |
| WBS | 0000801337 | 10-K | 2021-02-26 | 0000801337-21-000011 | wbs-20201231.htm | 1 |
| WBS | 0000801337 | 10-Q | 2021-05-06 | 0000801337-21-000019 | wbs-20210331.htm | 5 |
| WBS | 0000801337 | 10-Q | 2021-08-04 | 0000801337-21-000026 | wbs-20210630.htm | 10 |
| WBS | 0000801337 | 10-Q | 2021-11-03 | 0000801337-21-000035 | wbs-20210930.htm | 13 |
| WBS | 0000801337 | 10-K | 2022-02-25 | 0000801337-22-000011 | wbs-20211231.htm | 1, 12 |
| WBS | 0000801337 | 10-Q | 2022-05-13 | 0000801337-22-000031 | wbs-20220331.htm | 5 |
| WBS | 0000801337 | 10-Q | 2022-08-05 | 0000801337-22-000040 | wbs-20220630.htm | 10 |
| WBS | 0000801337 | 10-Q | 2022-11-04 | 0000801337-22-000046 | wbs-20220930.htm | 13 |
| WBS | 0000801337 | 10-K | 2023-03-10 | 0000801337-23-000013 | wbs-20221231.htm | 12 |
