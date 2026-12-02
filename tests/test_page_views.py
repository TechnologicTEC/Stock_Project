"""
engine/page_views.py and its hook in app/_auth.gate: a count of page views by
day, page and role. It must count, must not double-count Streamlit's re-runs,
must hold nothing that identifies a person, and must never break a page.
"""
import logging
from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

from db import session as db_session
from db.models import PageView
from engine import page_views

PAGES = Path(__file__).resolve().parent.parent / "app" / "pages"
DAY = date(2026, 12, 10)


def _rows():
    return {(r["day"], r["page"], r["role"]): r["views"] for r in page_views.counts()}


# --- the counter itself ------------------------------------------------------

def test_the_first_view_of_a_page_stores_a_count_of_one():
    assert page_views.record("health", "owner", day=DAY) is True
    assert _rows() == {(DAY, "health", "owner"): 1}


def test_a_second_view_the_same_day_adds_to_the_same_row():
    page_views.record("health", "owner", day=DAY)
    page_views.record("health", "owner", day=DAY)
    assert _rows() == {(DAY, "health", "owner"): 2}


def test_roles_are_counted_apart():
    page_views.record("health", "owner", day=DAY)
    page_views.record("health", "guest", day=DAY)
    assert _rows() == {(DAY, "health", "owner"): 1, (DAY, "health", "guest"): 1}


def test_days_are_counted_apart():
    page_views.record("health", "owner", day=DAY)
    page_views.record("health", "owner", day=date(2026, 12, 11))
    assert _rows()[(date(2026, 12, 11), "health", "owner")] == 1
    assert _rows()[(DAY, "health", "owner")] == 1


def test_the_day_defaults_to_todays_utc_date():
    from engine.time_utils import utcnow

    page_views.record("health", "owner")
    assert list(_rows()) == [(utcnow().date(), "health", "owner")]


def test_a_guest_view_is_counted_although_the_guest_session_is_read_only():
    """The shared demo is read-only for the guest's own data. A count is not
    their data, and a counter that skipped guests would read as 'no visitors'."""
    db_session.set_read_only(True)
    assert page_views.record("health", "guest", day=DAY) is True
    assert _rows() == {(DAY, "health", "guest"): 1}


def test_the_table_holds_no_column_that_could_identify_a_person():
    assert {c.name for c in PageView.__table__.columns} == {"day", "page", "role", "views"}


def test_a_name_that_is_not_a_plain_page_or_action_name_is_refused():
    """The name is the only free text. An email, a ticker in a URL or a typed
    question must not be able to get into the table through it."""
    for bad in ("someone@example.com", "screener run", "AAPL?x=1", "x" * 41, ""):
        assert page_views.record(bad, "owner", day=DAY) is False
    assert _rows() == {}


def test_an_unknown_role_is_refused():
    assert page_views.record("health", "someone@example.com", day=DAY) is False
    assert _rows() == {}


def test_a_database_failure_is_reported_and_logged_but_never_raised(monkeypatch, caplog):
    """Counting must not take a page down. But silence would read as 'nobody
    visited', so the failure is logged and the caller is told."""
    def broken():
        raise RuntimeError("database is away")

    monkeypatch.setattr(page_views, "get_session", broken)
    with caplog.at_level(logging.WARNING, logger="engine.page_views"):
        assert page_views.record("health", "owner", day=DAY) is False
    assert "page view not counted" in caplog.text and "RuntimeError" in caplog.text


# --- the hook every page goes through ----------------------------------------

def test_opening_a_page_counts_one_view_for_that_page_and_role():
    at = AppTest.from_file(str(PAGES / "9_settings.py"))
    at.run(timeout=30)
    assert not at.exception
    assert {(page, role): views for (_, page, role), views in _rows().items()} == {
        ("settings", "owner"): 1}


def test_streamlits_re_runs_of_one_session_are_not_counted_again():
    at = AppTest.from_file(str(PAGES / "9_settings.py"))
    at.run(timeout=30)
    at.run(timeout=30)   # what every click on the page does
    assert sum(_rows().values()) == 1


def test_a_new_session_is_counted_again():
    for _ in range(2):
        AppTest.from_file(str(PAGES / "9_settings.py")).run(timeout=30)
    assert sum(_rows().values()) == 2


def test_a_guest_turned_away_from_a_restricted_page_is_not_counted_as_a_view(monkeypatch):
    monkeypatch.setenv("DEV_LOGIN_EMAIL", "stranger@x.com")   # not allowlisted -> guest
    at = AppTest.from_file(str(PAGES / "9_settings.py"))
    at.run(timeout=30)
    assert _rows() == {}


def test_a_guest_on_an_open_page_is_counted_as_a_guest(monkeypatch):
    monkeypatch.setenv("DEV_LOGIN_EMAIL", "stranger@x.com")
    at = AppTest.from_file(str(PAGES / "8_chat.py"))
    at.run(timeout=30)
    assert not at.exception
    assert {(page, role) for (_, page, role) in _rows()} == {("chat", "guest")}


def _script_that_presses_a_button_twice():
    from app._auth import count_action, gate

    gate("main")
    count_action("screener.run")
    count_action("screener.run")


def test_an_action_is_counted_every_time_under_the_viewers_role():
    at = AppTest.from_function(_script_that_presses_a_button_twice)
    at.run(timeout=30)
    assert not at.exception
    assert {(page, role): views for (_, page, role), views in _rows().items()} == {
        ("main", "owner"): 1, ("screener.run", "owner"): 2}


def _script_with_a_box_that_stays_ticked():
    from app._auth import count_action, gate

    gate("main")
    count_action("news.cross_signal", once=True)


def test_an_action_marked_once_is_counted_once_per_session():
    """A ticked checkbox stays ticked on every re-run; that is one use, not many."""
    at = AppTest.from_function(_script_with_a_box_that_stays_ticked)
    at.run(timeout=30)
    at.run(timeout=30)
    assert {page: views for (_, page, _), views in _rows().items()}["news.cross_signal"] == 1


# --- the buttons that used to leave no trace ---------------------------------

EXPECTED_ACTIONS = {
    "2_screener.py": {"screener.run"},
    "4_news.py": {"news.refresh", "news.cross_signal"},
    "5_backtest.py": {"backtest.run"},
    "6_validation.py": {"validation.run", "validation.run_pooled"},
    "8_chat.py": {"chat.ask"},
}


def _actions_in(page_file: str) -> set[str]:
    import re

    source = (PAGES / page_file).read_text(encoding="utf-8")
    return set(re.findall(r"count_action\(\s*\"([^\"]+)\"", source))


def test_each_run_button_named_in_the_audit_is_counted():
    assert {f: _actions_in(f) for f in EXPECTED_ACTIONS} == EXPECTED_ACTIONS


def test_every_action_name_used_on_a_page_is_one_the_counter_accepts():
    """A name the counter refuses would never count, and look like 'never used'."""
    for page in PAGES.glob("*.py"):
        for name in _actions_in(page.name):
            assert page_views.record(name, "owner", day=DAY) is True, (page.name, name)


def test_asking_the_assistant_counts_one_question_and_stores_none_of_its_words():
    at = AppTest.from_file(str(PAGES / "8_chat.py"))
    at.run(timeout=30)
    at.chat_input[0].set_value("what is my portfolio worth?").run(timeout=30)
    assert not at.exception
    by_name = {page: views for (_, page, _), views in _rows().items()}
    assert by_name == {"chat": 1, "chat.ask": 1}


def _script_whose_counter_is_broken():
    import streamlit as st

    from app._auth import gate
    from engine import page_views

    def broken():
        raise RuntimeError("database is away")

    page_views.get_session = broken
    gate("main")
    st.write("the page still rendered")


def test_a_page_still_renders_when_the_counter_cannot_write(monkeypatch):
    monkeypatch.setattr(page_views, "get_session", page_views.get_session)  # restored after
    at = AppTest.from_function(_script_whose_counter_is_broken)
    at.run(timeout=30)
    assert not at.exception
    assert any("the page still rendered" in m.value for m in at.markdown)


# --- the migration that creates the table on Postgres -------------------------

MIGRATIONS = Path(__file__).resolve().parent.parent / "alembic" / "versions"


def _load_migration(prefix: str):
    import importlib.util

    (path,) = MIGRATIONS.glob(f"{prefix}_*.py")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_migration_builds_the_same_table_as_the_model():
    """The model makes the table on SQLite; the migration makes it on Postgres.
    If the two drift, production and the tests are no longer the same thing."""
    import sqlalchemy as sa
    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    migration = _load_migration("b1f4e6a2c9d0")
    engine = sa.create_engine("sqlite:///:memory:")
    with engine.begin() as conn:
        with Operations.context(MigrationContext.configure(conn)):
            migration.upgrade()
        built = sa.inspect(conn)
        columns = {c["name"]: (str(c["type"]), c["nullable"]) for c in built.get_columns("page_views")}
        primary_key = built.get_pk_constraint("page_views")["constrained_columns"]

    model = PageView.__table__
    assert set(columns) == {c.name for c in model.columns}
    assert primary_key == [c.name for c in model.primary_key.columns]
    assert all(nullable is False for _, nullable in columns.values())


def test_the_migration_follows_the_previous_head_and_is_the_only_head():
    import re

    downs, revs = set(), {}
    for path in MIGRATIONS.glob("*.py"):
        text = path.read_text(encoding="utf-8")
        rev = re.search(r"^revision: str = ['\"](\w+)['\"]", text, re.M).group(1)
        down = re.search(r"^down_revision[^=]*= ['\"]?(\w+)['\"]?", text, re.M).group(1)
        revs[rev] = down
        downs.add(down)
    assert [r for r in revs if r not in downs] == ["b1f4e6a2c9d0"]
    assert revs["b1f4e6a2c9d0"] == "a3c9e7d15f22"


def test_the_migration_can_be_undone():
    import sqlalchemy as sa
    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    migration = _load_migration("b1f4e6a2c9d0")
    engine = sa.create_engine("sqlite:///:memory:")
    with engine.begin() as conn:
        with Operations.context(MigrationContext.configure(conn)):
            migration.upgrade()
            migration.downgrade()
        assert not sa.inspect(conn).has_table("page_views")
