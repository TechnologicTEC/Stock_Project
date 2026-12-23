"""
A research run cannot reach Yahoo Finance, or any price source it has not
named (the owner, 7 Dec 2026).

WHAT HAPPENED. The engine decides its price source itself: the setting
PRICE_HISTORY_SOURCE if there is one, else Alpaca if a key is in the process,
else its no-key fallback, Yahoo Finance (engine.price_history
.canonical_source). On 7 Dec 2026 a research script asked the engine for bars
and set nothing. It ran in the working copy, where there is no key. The
engine chose Yahoo, fetched four tickers and wrote 7,203 rows to the scratch
database under the source "yfinance". Nobody had counted those calls, and the
script then compared Yahoo's bars as if they were the bars Phase 0 scored on.

THE RULE, IN CODE AND NOT ONLY ON PAPER. In a research run:
  - a script NAMES its price source, by setting PRICE_HISTORY_SOURCE (a pull's
    start-up, research.lab.pull.start_up, does it). With none named, asking
    the engine for bars is an error: NoPriceSourceNamed. It is never a
    fallback, and never an empty answer that would read as "no data";
  - the only source a research script may name is Alpaca (research/RULES.md,
    "Outside sources"). Yahoo Finance is refused even when it is named;
  - the engine may fetch only from the source that was named;
  - the Yahoo client itself refuses, whoever calls it.

WHEN IT ACTS. Only while the app's live engine is on a research scratch file
(<somewhere>/scratch/lab.db, where research.lab0.guard.use_scratch puts it
first in every research script). The app and its tests are not on that file,
pin Yahoo and stub its client; there the engine is left exactly as it is.

HOW IT IS PUT IN PLACE. Importing research.lab installs it: nothing a script
has to remember. The engine cannot be imported at that moment (it reads .env,
and the scratch guard must come first), so the guard waits: an import hook
puts the checks on engine.price_history and engine.data_sources
.yfinance_client the moment each is loaded.
"""
from __future__ import annotations

import importlib.abc
import os
import sys

ENV = "PRICE_HISTORY_SOURCE"
MAY_BE_NAMED = ("alpaca",)                       # research/RULES.md, "Outside sources"
SCRATCH_ENDS = "/scratch/lab.db"
_PRICES, _YAHOO = "engine.price_history", "engine.data_sources.yfinance_client"
GUARDED = (_PRICES, _YAHOO)                      # the engine modules the guard is put on (research.lab.script_scan reads this)


class NoPriceSourceNamed(RuntimeError):
    """A research run asked for prices from a source it did not name, or from one it may not name."""


def is_scratch_file(backend: str, database: str | None) -> bool:
    """Whether a database is a research scratch file: SQLite, at <somewhere>/scratch/lab.db."""
    return backend == "sqlite" and bool(database) and str(database).replace("\\", "/").endswith(SCRATCH_ENDS)


def active() -> bool:
    """Whether this process is a research run RIGHT NOW: the app's live engine is on a research scratch
    file. The live engine is asked, as research.lab0.guard.assert_scratch asks it; the DATABASE_URL
    setting is not, because a test that pointed the app at a scratch file leaves that setting behind
    after the engine has moved on.

    A process without the app's database module is not a research run. Any other error asking the live engine is
    raised, never read as "not a research run" (the owner, 14 Dec 2026, his ruling 4.8 on report 01a: "catch the import
    error alone"). Until then any error switched the guard off in silence."""
    try:
        from db import session as db_session
    except ImportError:
        return False
    url = db_session.get_engine().url
    return is_scratch_file(url.get_backend_name(), url.database)


def named() -> str:
    """The price source this research run named. NoPriceSourceNamed if it named none, or one it may not."""
    said = os.environ.get(ENV, "").strip().lower()
    if not said:
        raise NoPriceSourceNamed(
            f"this research run asked the engine for prices and named no source. Set {ENV} to one of "
            f"{', '.join(MAY_BE_NAMED)} before the engine is asked (a pull's start-up does). With none named the "
            "engine falls back to Yahoo Finance; a research run never does. Nothing was fetched.")
    if said not in MAY_BE_NAMED:
        raise NoPriceSourceNamed(
            f"this research run named the price source {said!r}. A research run may name only "
            f"{', '.join(MAY_BE_NAMED)} ({ENV}). Nothing was fetched.")
    return said


def _guard_prices(module) -> None:
    real_source, real_fetch = module.canonical_source, module._fetch_bars

    def canonical_source() -> str:
        return named() if active() else real_source()

    def _fetch_bars(ticker, start, end, source):
        if active() and source != named():
            raise NoPriceSourceNamed(f"a fetch of {ticker} from {source!r} was asked for in a research run that named "
                                     f"{named()!r}. Nothing was fetched.")
        return real_fetch(ticker, start, end, source)

    canonical_source.__doc__, _fetch_bars.__doc__ = real_source.__doc__, real_fetch.__doc__
    module.canonical_source, module._fetch_bars = canonical_source, _fetch_bars


class _Refusing:
    """Stands in front of the yfinance package inside the engine's Yahoo client."""

    def __init__(self, real):
        object.__setattr__(self, "_real", real)

    def __getattr__(self, name):
        if active():
            raise NoPriceSourceNamed(f"Yahoo Finance (yfinance.{name}) was reached for in a research run. A research run "
                                     "never asks Yahoo. Nothing was fetched.")
        return getattr(object.__getattribute__(self, "_real"), name)


def _guard_yahoo(module) -> None:
    if not isinstance(module.yf, _Refusing):
        module.yf = _Refusing(module.yf)


_GUARDS = {_PRICES: _guard_prices, _YAHOO: _guard_yahoo}


class _GuardOnImport(importlib.abc.MetaPathFinder):
    """Puts each guard on its module the moment the module has been loaded."""

    def find_spec(self, fullname, path, target=None):
        if fullname not in _GUARDS:
            return None
        for finder in sys.meta_path:
            if finder is self or not hasattr(finder, "find_spec"):
                continue
            spec = finder.find_spec(fullname, path, target)
            if spec is not None and spec.loader is not None:
                load = spec.loader.exec_module

                def exec_module(module, _load=load, _guard=_GUARDS[fullname]):
                    _load(module)
                    _guard(module)

                spec.loader.exec_module = exec_module
                return spec
        return None


_HOOK = _GuardOnImport()


def install() -> None:
    """Put the guard in place, once. A module the process has loaded already is guarded now."""
    if _HOOK in sys.meta_path:
        return
    sys.meta_path.insert(0, _HOOK)
    for name, guard in _GUARDS.items():
        if name in sys.modules:
            guard(sys.modules[name])


def installed() -> bool:
    return _HOOK in sys.meta_path
