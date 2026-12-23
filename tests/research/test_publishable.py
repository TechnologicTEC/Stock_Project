"""
What may be published from the usage audit (the owner, 3 Dec 2026).

The repository is public. The usage audit read production counts grouped by
role, and with one owner and one friend a "per role" row is a row about one
person. So the published evidence keeps aggregates only: how many accounts,
how many of them active. Everything per account is replaced by a note.
"""
from research.lab0 import publishable


def _results():
    return {
        "users_by_role": {"proves": "p", "sql": "s", "rows": [
            {"role": "friend", "users": 1, "last_sign_in": "2026-07-06T23:04:51", "signed_in_30d": 0},
            {"role": "guest", "users": 1, "last_sign_in": "2026-12-02T04:00:00", "signed_in_30d": 1},
            {"role": "owner", "users": 2, "last_sign_in": "2026-12-02T04:48:00", "signed_in_30d": 1}]},
        "holdings": {"proves": "p", "sql": "s", "rows": [{"role": "owner", "n_rows": 11, "first_date": "2025-08-03"}]},
        "user_credentials": {"proves": "p", "sql": "s", "rows": [{"role": "friend", "key_name": "X", "n_rows": 1}]},
        "table_sizes": {"proves": "p", "sql": "s", "rows": [{"table_name": "price_cache", "bytes": 1}]},
    }


def test_per_account_rows_are_replaced_by_the_aggregate():
    out = publishable.aggregates_only(_results())
    assert out["users_by_role"]["rows"] == [{"accounts": 4, "active_users": 1}]
    for name in ("holdings", "user_credentials"):
        assert out[name]["rows"] == []
        assert "not published" in out[name]["note"]


def test_nothing_about_one_person_is_left_anywhere_in_the_published_result():
    import json

    text = json.dumps(publishable.aggregates_only(_results()))
    for gone in ("friend", "owner", "last_sign_in", "2026-07-06", "first_date", "2025-08-03", '"n_rows": 11'):
        assert gone not in text


def test_shared_data_is_left_exactly_as_it_was():
    results = _results()
    assert publishable.aggregates_only(results)["table_sizes"] == results["table_sizes"]


def test_the_guest_demo_is_not_counted_as_an_active_user():
    # Every visitor shares the one demo account; its sign-in time says nothing about a person.
    assert publishable.aggregates_only(_results())["users_by_role"]["rows"][0]["active_users"] == 1


def test_a_result_already_reduced_is_left_alone():
    once = publishable.aggregates_only(_results())
    assert publishable.aggregates_only(once) == once
