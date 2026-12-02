"""db.session.describe_connection(): the line every scheduled job prints first,
so a run's log shows which database role it really used. After the switch to
the least-privilege role, that line is how to tell the switch took effect."""
from db import session as db_session


def test_sqlite_is_named_as_sqlite():
    assert db_session.describe_connection() == "SQLite (no row-level security)"
