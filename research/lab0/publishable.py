"""What the usage audit may publish (the owner, 3 Dec 2026).

The repository is public. The usage audit reads production counts grouped by
role. With one owner and one friend, a "per role" row is a row about one
person: how many holdings they have, when they last signed in, which keys they
stored. None of that is published.

`aggregates_only` reduces a result set to what is: the number of accounts and
how many of them are active. Rows of every per-account query are dropped and a
note is left in their place. Queries about shared data (jobs, caches, table
sizes) are left exactly as they were.

The full figures were kept in a local archive that is never pushed.
"""
from __future__ import annotations

# Queries whose rows describe accounts rather than the platform.
PER_ACCOUNT = ("users_by_role", "holdings", "transactions", "cash_flows", "wallet", "watchlist",
               "screener_scores", "backtest_runs", "user_credentials")
NOTE = ("Per-account rows are not published. Aggregate only: see users_by_role. "
        "The full figures are in the local archive.")


def aggregates_only(results: dict) -> dict:
    """A copy of `results` with every per-account row removed.

    An active user is an account, other than the shared guest demo, that signed
    in within 30 days. The guest demo is left out because every visitor shares
    it: its sign-in time says nothing about a person.
    """
    out = dict(results)
    users = results.get("users_by_role", {}).get("rows") or []
    if users and "accounts" in users[0]:
        summary = users                                   # already reduced
    else:
        summary = [{
            "accounts": sum(int(r.get("users") or 0) for r in users),
            "active_users": sum(int(r.get("signed_in_30d") or 0) for r in users if r.get("role") != "guest"),
        }]
    for name in PER_ACCOUNT:
        if name not in results:
            continue
        entry = {k: v for k, v in results[name].items() if k in ("proves", "sql")}
        entry["rows"] = summary if name == "users_by_role" else []
        entry["note"] = NOTE
        out[name] = entry
    return out
