"""The workflows' install steps, and the retry script they go through.

An install that fails on a PyPI blip fails the whole job — for trade-bot, a run
that places nothing. Every `pip install` goes through scripts/retry.sh, and the
script is run here for real rather than read.
"""

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
RETRY = (ROOT / "scripts" / "retry.sh").as_posix()


def test_every_pip_install_in_every_workflow_is_retried():
    installs = []
    for path in WORKFLOWS:
        for line in path.read_text(encoding="utf-8").splitlines():
            if "pip install" in line:
                installs.append((path.name, line.strip()))

    assert installs, "no install steps found — has the layout changed?"
    bare = [(name, line) for name, line in installs
            if not re.match(r"- run: bash scripts/retry\.sh pip install ", line)]
    assert not bare, f"install steps without the retry: {bare}"


def test_every_job_connects_as_the_least_privilege_role():
    """The jobs run as `copilot_app` (secret APP_DATABASE_URL), not as `postgres`
    (WARM_DATABASE_URL), which bypasses row-level security. tests/
    test_app_role_postgres.py shows each job's database code works as that role."""
    urls = []
    for path in WORKFLOWS:
        for line in path.read_text(encoding="utf-8").splitlines():
            if re.match(r"\s*DATABASE_URL:", line):
                urls.append((path.name, line.split("#")[0].strip()))

    assert len(urls) == 6, f"expected one DATABASE_URL per job, found {urls}"
    wrong = [(name, line) for name, line in urls
             if line != "DATABASE_URL: ${{ secrets.APP_DATABASE_URL }}"]
    assert not wrong, f"jobs not on the least-privilege role: {wrong}"


# --------------------------------------------------------------------------
# The snapshot job (.github/workflows/snapshot-data.yml, scripts/snapshot_data.py).
# It reads the database and writes to one private dataset, so it is given the
# least it needs: the least-privilege database role and one token.
# --------------------------------------------------------------------------

SNAPSHOT = ROOT / ".github" / "workflows" / "snapshot-data.yml"


def _crons(path: Path) -> list[str]:
    return re.findall(r'^\s*-\s*cron:\s*"([^"]+)"', path.read_text(encoding="utf-8"), re.MULTILINE)


def test_the_snapshot_runs_twice_a_week_after_the_weekend_screens():
    """Sunday and Wednesday 15:30 UTC: Monday and Thursday 4:30am in the NZ
    summer. A leaderboard lasts a week and a headline about ten days, so one
    failed run loses nothing."""
    assert sorted(_crons(SNAPSHOT)) == ["30 15 * * 0", "30 15 * * 3"]
    sunday_screen = [c for c in _crons(ROOT / ".github" / "workflows" / "screen-leaderboard.yml") if c.endswith(" 0")]
    assert len(sunday_screen) == 1
    minute, hour = (int(x) for x in sunday_screen[0].split()[:2])
    # The longest Sunday screen seen was 102 minutes (22 Nov 2026). Two hours is the least gap allowed.
    assert (15 * 60 + 30) - (hour * 60 + minute) >= 120


def test_the_snapshot_is_given_only_the_database_role_and_its_own_token():
    text = SNAPSHOT.read_text(encoding="utf-8")
    code = "\n".join(line.split(" #")[0] for line in text.splitlines() if not line.lstrip().startswith("#"))
    assert sorted(set(re.findall(r"secrets\.([A-Z0-9_]+)", code))) == ["APP_DATABASE_URL", "HF_SNAPSHOT_TOKEN"]
    assert "HF_SNAPSHOT_TOKEN: ${{ secrets.HF_SNAPSHOT_TOKEN }}" in code
    assert "SNAPSHOT_DATASET: ${{ vars.SNAPSHOT_DATASET }}" in code
    assert "run: python scripts/snapshot_data.py" in code
    assert "pip install -r requirements-snapshot.txt" in code
    assert re.search(r"^concurrency: snapshot-data$", code, re.MULTILINE)


def test_a_hand_run_can_accept_a_smaller_count_without_a_token_on_the_pc():
    """The "Run workflow" button takes `allow_smaller` (Tane, 10 Dec 2026) and the
    job reads it as SNAPSHOT_ALLOW_SMALLER. Optional and blank by default, so the
    timer's runs and the schedule's pass nothing."""
    text = SNAPSHOT.read_text(encoding="utf-8")
    block = re.search(r"^\s{6}allow_smaller:\n((?:\s{8}.*\n)+)", text, re.MULTILINE)
    assert block, "workflow_dispatch has no allow_smaller input"
    assert "required: false" in block.group(1) and 'default: ""' in block.group(1)
    step = text.split("- name: Take the snapshot")[1]
    assert "SNAPSHOT_ALLOW_SMALLER: ${{ inputs.allow_smaller }}" in step
    assert step.index("SNAPSHOT_ALLOW_SMALLER") < step.index("run: python scripts/snapshot_data.py")


def test_the_snapshot_installs_only_what_it_imports():
    wanted = {"sqlalchemy", "psycopg2-binary", "python-dotenv", "pyarrow", "huggingface_hub"}
    listed = {re.split(r"[<>=!~ ]", line.strip(), maxsplit=1)[0]
              for line in (ROOT / "requirements-snapshot.txt").read_text(encoding="utf-8").splitlines()
              if line.strip() and not line.lstrip().startswith("#")}
    assert listed == wanted


# --------------------------------------------------------------------------
# The script itself. Each attempt appends a line to a file, so the test counts
# the attempts that actually ran; `fail_first` is how many of them fail.
# --------------------------------------------------------------------------

BASH = shutil.which("bash")
needs_bash = pytest.mark.skipif(BASH is None, reason="bash not installed")


def _retry(tmp_path, *, fail_first, exit_code=1):
    cmd = (f'echo x >> attempts; '
           f'[ "$(wc -l < attempts)" -gt {fail_first} ] || exit {exit_code}')
    result = subprocess.run(
        [BASH, RETRY, BASH, "-c", cmd],
        cwd=tmp_path, capture_output=True, text=True, timeout=30,
        env={**os.environ, "RETRY_DELAY": "0"},
    )
    attempts = (tmp_path / "attempts").read_text().count("x")
    return result, attempts


@needs_bash
def test_a_command_that_works_runs_once(tmp_path):
    result, attempts = _retry(tmp_path, fail_first=0)
    assert result.returncode == 0
    assert attempts == 1
    assert result.stderr == ""


@needs_bash
def test_a_blip_is_retried_until_it_works(tmp_path):
    result, attempts = _retry(tmp_path, fail_first=2)
    assert result.returncode == 0
    assert attempts == 3
    assert result.stderr.count("::warning::") == 2


@needs_bash
def test_a_real_failure_stops_after_three_and_keeps_its_exit_code(tmp_path):
    result, attempts = _retry(tmp_path, fail_first=99, exit_code=7)
    assert result.returncode == 7
    assert attempts == 3
    assert "::error::" in result.stderr
