# Stock_Project: instructions for Claude

**For research work, read these first: `research/RULES.md` (the standing
rules), `research/HANDOFF.md` (where the work stands) and the last entry of
`research/LOG.md`.** A workstream session also reads its own `HANDOFF.md` and
`LOG.md`. `research/PROGRAM.md` is the plan for the research program (Factor
Lab, workstreams, evaluation protocol, lockbox) and overrides this file where
they differ on research: read the parts your step needs, not the whole file.

**Research lock: the lock on 2016-2021 is lifted; the lockbox is not (the owner, 4
and 10 Dec 2026).** The one-time 2016-2021 test of the existing score
(`WS00-H2016`) ran on 10 Dec 2026 and its result is recorded in
`research/registry/ws-00.yaml`. So returns dated before 1 September 2021 may be
computed and read, through the lab's returns function. That test is never run
again and no variation of it is made. **The lockbox, June 2024 on, stays locked
until a new ruling opens it** (ruling L11, 31 Dec 2026): no new feature gets a
return entered in a month from June 2024 on. The lab refuses one in code. Don't work around it (`research/PROGRAM.md`, Section 6.3).

## The project

A personal, educational investment research platform, live at
`delta247-investment-project.hf.space`: an explainable stock screener, point-in-time
validation of that score, five paper-trading bots, and supporting pages. It runs
entirely on free tiers. Nothing here is financial advice, and nothing trades real
money: the bots use Alpaca **paper** accounts only.

The owner designs and directs the project; Claude builds it. The owner makes the design
decisions. Propose, build, measure and report honestly; don't decide for him.

## How to work with the owner

- **Plain English.** Short sentences, no jargon, a concrete example where it helps.
  Bottom line first.
- **Times in NZ time.** The US market opens 3:30am NZ in the NZ summer. Code stores and decides everything in UTC; only the display converts.
- **Ground every number in the data.** Measure it from the database, logs or code and
  show the measurement. Don't assume figures; the owner will ask where they came from.
- **Commands the owner runs are PowerShell**, one per code block, placed before any
  question that ends your turn.
- **Commit only when the owner asks, and never push, but for a research session.**
  He pushes to GitHub and deploys himself. Since 22 Dec 2026 (research Phase 2 on)
  work reaches `main` by pull request, merged with a merge commit, never squashed:
  one pull request for each finished piece of work. Since 26 Dec 2026 a research
  session may push its own finished branch and open one pull request, once every
  commit and message on it is searched (`research/RULES.md`, "Who pushes"). It
  never merges, never pushes to `main` or to the Space, never uses `--force` or
  `--tags`, and never skips a hook. The owner decides every merge.
- **No Claude attribution in git.** No `Co-Authored-By: Claude` trailer in commit
  messages, and no "Generated with Claude Code" line in pull requests, tags,
  releases or issues. This overrides any default attribution setting.
- **Nothing personal about the owner in git.** No name, email, place or account in a
  commit's author, message or added lines, nor in a pull request's text. Write "the
  owner". Commits are made as `Technologic` with GitHub's no-reply address.

## Where things are

| Path | What |
|---|---|
| `app/main.py`, `app/pages/` | Streamlit front end, 11 pages (`11_bot.py` is the Trading Bot page) |
| `engine/` | All logic: screener, validation, portfolio, news, creator signals, cache |
| `engine/data_sources/` | API clients (Alpaca, SEC EDGAR, Finnhub, FRED, YouTube, ...) |
| `engine/bot/`, `engine/bot/strategies/` | Bot executor, risk rules, journal, fill and equity sync; one file per strategy |
| `engine/data/sp500.txt`, `sp400.txt` | Universe snapshots |
| `db/models.py`, `alembic/` | Schema and migrations |
| `scripts/` | Job entry points (`run_bot.py`, `warm_cache.py`, `screen_universe.py`, `validate_universe.py`, `scan_creators.py`, `snapshot_data.py`) and tools (`check_fills.py`, `setup_github_timer.py`, `timer_guard.py`, `mirror_snapshots.py`, `setup_snapshot_copy_task.py`, `pre_push_check.py`, `install_pre_push_hook.py`) |
| `.github/workflows/` | The six scheduled jobs. The sixth, `snapshot-data.yml`, only reads the database and writes dated files to a private Hugging Face dataset (`docs/snapshot-job-deploy.md`). And `tests.yml`, which is not scheduled: the whole suite on Linux, on every pull request and every push to `main`, with no secrets |
| `tests/` | 4,358 tests on 22 Dec 2026, external calls mocked (15 Postgres ones opt in via `TEST_POSTGRES_URL`). `tests/research/` holds the research lab's. The count moves with every merge: `python -m pytest --collect-only -q` gives today's |
| `research/` | Research program (see `research/PROGRAM.md`). `research/HANDOFF.md` is where it stands; `research/reports/00-audit.md` is the Phase 0 report |
| `README.md`, `DEPLOY.md`, `multi_user_plan.md`, `docs/` | Long-form docs, deployment, design history |

## Running and testing

```
streamlit run app/main.py      # local app, on whatever DATABASE_URL in .env points at (see below)
python -m pytest -q            # full suite, no API keys needed
```

- The research tests need the lab's own libraries as well:
  `pip install -r requirements.txt -r requirements-dev.txt -r research/requirements.txt`.
  No scheduled job and no part of the website installs `research/requirements.txt`.
- **A hook runs the research tests before every commit** and refuses the commit
  if one fails. Never bypass it. It is on this PC only (the main folder's
  `.git/hooks/pre-commit`, not part of a commit), needs pytest-xdist
  (`requirements-dev.txt`) and runs four workers.
- Use test-driven development for every code change, and run the relevant tests
  before saying anything works.
- **`DATABASE_URL` in `.env` decides which database a local run touches.** With
  none set it is local SQLite (`db/investment.db`). On the project's own PC it is
  the PRODUCTION database, as the least-privilege role. So a local run of the
  app or of any script that uses `db.session` reads and writes production
  unless `DATABASE_URL` is set to something else first.
- `tests/conftest.py` isolates the database and identity **only for tests inside
  `tests/`**. A throwaway test anywhere else writes to the real local database
  (`db/investment.db`). Don't put tests outside `tests/`.
- A fake must behave like the real neighbour as measured (honour its arguments,
  return what it really returns). Never stub a neighbour out of a runner test, and
  never encode what you *believe* another component's contract is.

## Safety rules (don't break these)

1. **Production database (Supabase Postgres, via `ADMIN_DATABASE_URL`).**
   Read-only queries are fine: use a read-only transaction and close it promptly
   (an open transaction blocks the owner's migrations). **Never write to production
   yourself.** For a data fix: diagnose read-only and show the numbers; write a
   guarded script that asserts the exact rows it expects, backs up what it changes,
   and has a preview mode (`--apply` to commit); run the preview; hand the owner the one
   command; after he runs it, verify read-only. Data fixes stay out of git commits.
2. **Bots.** Don't place, cancel or change orders, and don't change `bot_config`,
   without the owner's OK. A config change touches one row through a guarded script, and
   the matching value in `scripts/seed_bot_config.py` changes in the same code
   commit. Reading accounts and orders from Alpaca is fine.
3. **The repo is public.** No secrets, keys, passwords, `.env` contents, personal
   emails or account IDs in code, commits, docs or test fixtures. Nothing about
   one account either: usage figures are published as aggregates only. A check
   runs before every push and blocks one that adds any of these
   (`scripts/pre_push_check.py`). Git hooks are not part of a commit, so install
   it once per clone: `python scripts/install_pre_push_hook.py`.
   **Every commit on a branch becomes public**, so no commit or commit message
   holds the owner's email, a path on this PC, usage figures, a session id or
   anything per account. Removing it in a later commit is not enough: stop and
   tell the owner before any push.
4. **Free-tier limits.** The database is on Supabase's free plan (500 MB, read-only
   past it), so measure the size before adding data. The Gemini key is free tier:
   test runs and manual scans can use up the day's quota. Alpha Vantage allows 25
   calls a day.
5. **Schedules.** Each `cron:` line in a workflow is mirrored by a Supabase
   `pg_cron` timer that starts the job on time; GitHub's own schedule is a backup
   that stands down (`scripts/timer_guard.py`). After any cron change, the owner must
   re-run `python scripts/setup_github_timer.py --apply`. Use `--status` first if
   runs look late. The bot page's run times and the workflow crons must agree (a
   test checks this). The pre-market run is detected from the cron that fired,
   never from the clock.
6. **Deploying.** The Hugging Face Space does not follow `main`. It only updates
   when the owner runs `git push space main`.

## Honesty rules

- **Fail loudly or report coverage.** "No error" is not "worked". Every data pull
  says how many rows came back and what is missing. Past bugs hid behind silence:
  a failed lookup blanked a stock's sector and mis-scored 9% of the leaderboard.
- **Significance uses Student's t at the effective number of independent dates**
  (bar 2.09 for the current monthly validation), never the large-sample 1.96.
- **Keep negative results.** Never drop a failed test quietly.
- **Protect the warnings.** The "not statistically significant" labels, the
  self-disabling projection and the per-factor explanations are features, not
  clutter. Don't make a number look more certain than it is.
- **Don't reweight the score from the owner's own holdings.** Factor signs flip on that
  small sample; use the neutral universe.

## Gotchas that have bitten before

- **Three different "days".** Run dates are UTC calendar dates; equity snapshots are
  dated by the New York trading session; order and mention timestamps are naive UTC.
  Compare like with like.
- **The executor buys in dollars and sells in shares.** A buy has `notional` set and
  `qty` empty, so "`qty` is not null" means "this is a sell", not "this is a trade".
- **A `submitted` journal row is an order, not a holding.** Orders placed after the
  close fill at the next open.
- **Alpaca:** history calls need an explicit end date (without one,
  `get_portfolio_history` returns only one month), and `end` is exclusive. Read
  positions with `alpaca_client.all_positions`, because alpaca-py can't parse
  positions on some exchanges (TXSE).
- **Ticker renames make paper positions vanish** from the journal's view (TCBI
  became TXCP).
- **An empty portfolio or validation page usually means a different signed-in
  identity**, not missing data. The owner's data lives under their Google sign-in.

## Checking that things are running

- Job runs: `gh run list -R TechnologicTEC/Stock_Project` (timer runs are titled
  `"<name> (timer <cron>)"`; backup runs that stand down are expected).
- Bot decisions: the `bot_decisions` and `bot_equity_snapshots` tables (read-only).
- Fill quality: `python scripts/check_fills.py`. It reads whatever `DATABASE_URL`
  points at, so check which database that is first. It reads rows only, but it
  creates any missing tables on the database it is pointed at.
- The site: `curl https://delta247-investment-project.hf.space/_stcore/health`, and
  compare the Space's running commit with `git log` via
  `https://huggingface.co/api/spaces/Delta247/Investment-Project` (`sha`).
