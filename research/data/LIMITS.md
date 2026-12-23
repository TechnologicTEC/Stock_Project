# Provider limits

**`research/RULES.md` sets the limits a research session works to** ("Outside
sources"): Alpaca, for one, at most 100 calls a minute, between noon and
midnight NZ. This file says what each provider allows and what Phase 0 did. A
workstream does not pull data: it writes a request in `research/requests/` and
the lead pulls. (Added 22 Dec 2026, on the owner's rulings on report 01c.)

Checked 2 Dec 2026 (UTC). Every limit below comes from one of three places, and
the table says which:

- **Docs**: the provider's own page, fetched on the date above.
- **Code**: a constant or comment in this repo (what we actually do).
- **Measured**: a rate-limit header returned by one cheap live call.

"Not verified" means the page did not load or did not state it. Nothing here is
filled in from memory. Recheck a row before relying on it for a large pull.

## Data providers the platform already uses

| Provider | Used for | Free limit (docs) | What our code does | Measured |
|---|---|---|---|---|
| **Finnhub** | Live fundamentals, profile (sector), recommendations, insider sentiment, news, earnings calendar | Not verified: the docs and pricing pages returned no content | No limiter in the client (`finnhub_client.py:7`). Only `warm_cache.py:43` paces it, at 1.1 s a call. The weekly screen and the validation run unthrottled and lean on the stale-cache fallback | `X-Ratelimit-Limit: 60` per minute on `/quote` |
| **Alpaca market data** (Basic) | Daily bars, quotes, corporate actions | 200 historical calls a minute. History since 2016. The latest 15 minutes are withheld. Real-time is IEX only | Bars window clamped 16 minutes back (`alpaca_client.py:30`). No rate constant | `X-Ratelimit-Limit: 200` per minute |
| **Alpaca paper trading** | The five bots; manual paper orders | 200 requests a minute per account (support page dated Dec 2022) | Five key pairs, one per bot | `X-Ratelimit-Limit: 1000` per minute on `/v2/clock`. Higher than the docs say; the docs page is old |
| **SEC EDGAR** (`data.sec.gov`) | XBRL company facts, filings, 8-K releases, ticker list | 10 requests a second across all machines. A declared User-Agent is required. No key | 0.11 s minimum gap between calls (`edgar_client.py:24`). `get_cik_for_ticker` re-downloads the whole ticker file on every call | No rate-limit headers |
| **FRED** | Risk-free rate, USD/NZD fallback | 120 requests a minute. No daily limit stated | No limiter; 24-hour cache | No rate-limit headers |
| **Frankfurter** | Exchange rates | "There are no quotas." Abuse limiting exists, no number given | 2 attempts, 12-hour cache | No rate-limit headers |
| **yfinance** (Yahoo) | Price fallback; analyst rating-change history | Unofficial; no documented limit. Blocks datacenter IPs (`validate_universe.py:95-98`) | 8 s timeout, no retry. Failures return an empty list | Not measured |
| **Google News RSS** | Headlines | "No documented rate limit" (`rss_client.py:3`) | 15 s timeout | Not measured |
| **GDELT via BigQuery** | Historical news tone (off in the monthly job) | Not verified: the BigQuery pricing page came back truncated | Dry run first; skipped above 60 GB scanned; hard cap 80 GB billed (`gdelt_client.py:55-56`) | Not measured |
| **Gemini** (`gemini-2.5-flash`) | Assistant, ticker extraction, sponsorship check | Not stated: the page says limits "can be viewed in Google AI Studio" | Up to 3 calls per new video. The README records 20 requests a day (`README.md:132`), not re-checked here | Not measured (would spend the day's quota) |
| **Supadata** | YouTube transcripts | 100 credits a month, 1 request a second. 1 transcript = 1 credit; a generated transcript costs 2 credits a minute. No rollover | About 1 a day (`docs/creator-signals-plan.md:199`) | Not measured |
| **YouTube Data API** | Channel uploads | 10,000 units a day. `playlistItems.list` and `channels.list` cost 1 unit each | About 8 units a day (`youtube_data_api.py:9-13`) | Not measured |
| **Hugging Face Hub** | FinBERT model download | Per 5 minutes, free user: 1,000 API calls, 5,000 file resolves | Model cached after first download | Not measured |
| **Resend** | Creator digest email | 100 emails a day, 3,000 a month | One digest per scan at most | Not measured |

## Connectors (this session only, not used by any production job)

| Connector | Free limit (docs) | Status on 2 Dec 2026 |
|---|---|---|
| **Alpha Vantage** | 25 requests a day. Premium from $49.99 a month (75 a minute, no daily limit) | Usable. Phase 0 budget: at most 8 of the 25 a day. Used so far: 0 |
| **Financial Modeling Prep** | Not verified: the pricing page refused the fetch (HTTP 403) | Connected. Limits unknown, so treat every call as scarce until one call shows them |
| **Financial Datasets** | No free tier. $20 buys 1,000 requests; $200 a month buys 100,000 | **Not usable for free.** Account reports plan "none", balance $0.00, status "out_of_funds" (its own free balance check). The site says it covers 27,530 tickers including delisted, over 30 years: untested |
| **Exa**, **browser-use**, **Research Desk reference lookup** | n/a | Exa needs sign-in. The other two failed to connect |

## Infrastructure

| Service | Free limit (docs) | Where we stand |
|---|---|---|
| **Supabase** (Free) | 500 MB database (billing quota). 5 GB egress a month. 1 GB file storage. Pauses after 1 week idle. The same docs also say the Free disk is 2 GB and the database turns read-only at 95% disk use. The two pages disagree, so plan against the lower figure | **362.9 MB used** (measured 2 Dec 2026). `price_cache` 218 MB, `news_cache` 61 MB, `fundamentals_cache` 52 MB, `api_cache` 17 MB. Pro is from $25 a month with 8 GB |
| **GitHub Actions** (public repo) | Standard runners are free. 6 hours a job. 20 concurrent jobs | Longest job: monthly validation, 290 to 350 minutes of a 350-minute limit |
| **GitHub REST API** (token) | 5,000 requests an hour; 80 content-creating requests a minute | The Supabase timer dispatches about 80 runs a week |
| **Hugging Face Spaces** (free CPU) | 2 vCPU, 16 GB RAM, 50 GB non-persistent disk. Sleeps when unused (period not stated) | The live app |

## Paid price data, for the survivorship decision later

Prices from each provider's own page. Delisted coverage still has to be tested
or confirmed before any of these is recommended.

| Provider | Free plan | Cheapest useful paid plan | Delisted US stocks |
|---|---|---|---|
| **Tiingo** | 50 requests an hour, 1,000 a day, 500 symbols a month. Needs an account | $30 a month ($300 a year), 100,000 requests a day | Not stated on the pricing page |
| **EODHD** | 20 calls a day, 1 year of history | $19.99 a month ($199 a year), 30+ years, 100,000 calls a day | Not stated on the pricing page |
| **Financial Datasets** | None | $20 per 1,000 requests | Site says yes. Untested |
| **Alpha Vantage** | 25 calls a day | $49.99 a month | To be tested on a small sample (Step 3) |
| **FMP** | Not verified | Not verified | Not verified |

## Rules for research pulls

1. **SEC**: stay at the code's 0.11 s gap (about 9 a second). Download each
   company's facts once into `research/data/raw/edgar/` and never again. Map
   tickers to CIKs from one saved copy of the ticker file, not per call.
2. **Alpaca**: 200 calls a minute is what it allows; a session makes at most
   100 (`research/RULES.md`). One call per ticker covers the full history, so
   about 900 names is about 9 minutes per price series type at that pace.
3. **Finnhub**: 60 a minute, shared with the live jobs on the same key. Research
   does not call it, with one exception (2 Dec 2026): a single paced pull of
   sector profiles for past index members, at most 270 calls, 1.5 seconds apart
   (40 a minute), saved to disk and never repeated. Sectors for today's names
   come from the copied profiles.
   **The owner, 3 Dec 2026:** that one pull is accepted. The rule stays "ask
   first". A request to call Finnhub must state:
   - the number of calls;
   - the pace, no faster than 30 a minute (half the limit);
   - a time window away from the live jobs' scheduled runs.
   The live jobs' scheduled starts, in UTC (`.github/workflows/`): creator
   signals at 00:00, 06:00, 12:00 and 18:00 every day; the trading bot at
   12:30 Monday to Friday and 21:45 Sunday to Thursday; the cache warm-up at
   21:30 Monday to Friday; the leaderboard screen at 13:10 on Saturday and
   Sunday; the validation at 04:00 and 16:00 on the 1st of the month. Read the
   workflow files again before asking: the schedule can change.
   What the pull actually did (`finnhub_pull_check.json`): 254 calls in 20.7
   minutes, 12.3 a minute, from 08:36 to 08:57 UTC on 2 Dec. No live job ran
   in that time.
4. **Alpha Vantage**: 8 calls a day at most in Phase 0, each one written in
   `research/LOG.md` before it is spent. A workstream that uses the connector
   writes its calls in its own `LOG.md`.
5. **Gemini, Supadata**: not called by Phase 0 at all.
6. **Production database**: small read-only reads only. 23.8 MB was read once on
   2 Dec 2026 against a 5 GB monthly egress allowance. On 3 Dec 2026 the
   by-hand weekly copy read 244 MB, of which 200 MB was the raw-numbers table
   (`fundamentals_cache`): each row carries a long history block. A by-hand
   copy should not read that table whole again. The snapshot job reads only
   its block of current values.

## Storage limits read for the snapshot proposal (3 Dec 2026)

| Store | Free limit | Source |
|---|---|---|
| Supabase Storage | 1 GB in all, 50 MB a file | supabase.com/pricing and supabase.com/docs/guides/storage/uploads/file-limits |
| Hugging Face Hub, private | 100 GB per free account | huggingface.co/docs/hub/storage-limits |
| GitHub repository | ideally under 1 GB, under 5 GB strongly recommended; 100 MB a file | docs.github.com, "About large files on GitHub" |

Nothing was uploaded to any of them; these are the published figures only.

## What the data itself is missing (found in Phase 1, 4 and 5 Dec 2026)

Limits of what a provider holds, not of how fast it may be asked. Each is
measured; the files are in `research/workstreams/phase-1/results/`.

- **Alpaca's dividend list misses some special dividends. WS-07 must build
  dividend features from SEC filings, not from Alpaca** (the owner, 4 Dec 2026).
  Alpaca's fully adjusted prices follow its own list, so a dividend the list
  lacks is missing from total returns too.
  - Known cases: Cracker Barrel, where the filings give a regular and a
    special dividend for the quarter to late July in each of 2016 to 2019
    (4.40, 4.70, 5.00 and 4.30 a share) and Alpaca lists one dividend each
    July (3.25, 1.20, 3.75 and 1.30). Ford, first quarter of 2016: 0.40 a
    share in its filings, 0.15 listed.
  - Cadence Bank (the key CADE), 14 December 2021: its own dividend of 0.20
    a share is listed under its earlier ticker BXS, six weeks after the
    ticker changed, and is neither in the list under CADE nor in the
    series, which carries no step that day. It is 0.69% of the close the
    day before (29.17). One S&P 400 member hold of 21 trading days contains
    it, a validation month. A known limit, not fixed (the owner, 12 Dec 2026;
    `other_companys_dividends_by_ruling.json`).
  - Where Alpaca lists a dividend at an amount DIFFERENT from a cited
    filing, the filed amount is used (the owner, 12 Dec 2026): a table of such
    days, `dividends_at_the_filed_amount.csv`, read by the price door. It
    holds one day, Macerich's of 21 April 2020 (listed 1.40 and 0.50, filed
    0.50). No other day was looked for under the rule. Cracker Barrel's and
    Ford's above are not in the table and stay known limits.
  - How common, as far as an automatic count against the filings can say
    (`dividend_check_extension.json`, 5 Dec 2026): of 10,388 dividends or
    years filed by January members of the two indexes in 2016 to 2020, 10,139
    are in the series (97.6%) and 249 are flagged (2.4%). The flag rate is not
    a miss rate. It includes tagging and rounding that are not missing
    dividends, and a planted missing dividend is seen only about 6 times in
    10. Declarations were not read beyond the two known companies.
  - Where Alpaca does list two dividends on one day, the series has both
    (133 of 152 such days; the other 19 are too small to see or fit neither;
    `same_day_dividends.json`).
- **SEC filings do not give every company's dividend per share as a tagged
  fact.** 1,137 of 4,524 name-years (2016 to 2020) have no per-share fact
  under `CommonStockDividendsPerShareDeclared` or
  `CommonStockDividendsPerShareCashPaid`, and the price series shows
  dividends in some of them (236 of all the name-years not judged). A
  dividend feature built from filings needs more than those two tags.
- **A dividend read back out of adjusted prices is good to about a cent,
  times any later split.** Closes are saved to the cent. Behind a 5-for-1
  split a cent of rounding is 5 cents a share (Tractor Supply, 2016).
- **Alpaca's corporate-actions `start` and `end` are matched against the day
  a dividend is paid, not its ex-date.** Asking for 1 to 4 December returned
  dividends with ex-dates in October and November. To find an ex-date, ask
  for pay days up to a few months after it (`dividends_between_pulls.json`).
- **An adjusted close depends on the day it is asked for.** Two pulls two
  days apart differ for every name with a dividend in between. Chain
  returns; never compare adjusted levels between two files.
- **Asked by an old ticker, Alpaca carries on into whoever used that ticker
  next,** with no error (13 of 23 answers on 4 Dec). Every piece of a series
  needs an end date with evidence (`price_pieces.csv`).

## Not verified (to recheck)

- Finnhub's documented limit (docs page did not render). The live header says 60
  a minute.
- FMP's free limit and whether its plan includes historical index constituents.
- BigQuery's free query allowance.
- Gemini's free requests a day for `gemini-2.5-flash`.
- Supabase: which figure triggers read-only on the Free plan, 500 MB or 95% of
  the 2 GB disk.
- GitHub's rule that scheduled workflows stop after 60 days of repo inactivity
  (not on the pages read).
- Delisted-stock coverage at Tiingo and EODHD.
- Supabase's free data-transfer allowance: its own pages disagree (5 GB on the pricing
  page, 10 GB on the bandwidth page).
- Whether a free GitHub plan can block rewriting history on a private repository.
- FINRA short interest: how far back its published history goes.
