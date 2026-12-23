"""
The feature interface and the four existing factors wrapped (plan task 2.14,
second half).

A feature is `compute(panel, as_of) -> Series[key -> value]` with a label. The
panel it is handed is a VIEW cut off at the as-of day: asking it for anything
later is an error, not a value (gate check P1-G4). The four existing factors
and their composite are the engine's own functions, called through Phase 0's
rebuild loop; nothing about a factor is written again here.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

import pandas as pd
import pytest

from research.lab import loader
from research.lab.calendar import Month
from research.lab.features import existing, interface
from research.lab0 import rebuild
from tests.research.test_rebuild import _pit, _prices, no_fetching  # noqa: F401  (the fixture)

AS_OF, ENTRY = date(2025, 6, 2), date(2025, 6, 3)


def _handed(key: str, *, pit: dict, frame: pd.DataFrame, raw_times: float = 1.0, splits=(), profile=("Utilities", "Electric Utilities", "Co"),
            as_of: date = AS_OF) -> loader.Handed:
    return loader.hand_over(key=key, ticker=key, as_of=as_of, cik="0000000001", pit=pit, closes=frame,
                            raw={day: close * raw_times for day, close in frame["close"].items()}, splits=list(splits), profile=profile)


def _two() -> dict[str, loader.Handed]:
    return {"AAA": _handed("AAA", pit=_pit(1e9, 1.5e8, 1e8), frame=_prices(50, 0.05), profile=("Technology / Software", "Software", "Aaa Inc")),
            "BBB": _handed("BBB", pit=_pit(4e9, 2.0e8, 5e8), frame=_prices(20, -0.004))}


# --- the engine's own scores, from what the loader hands over -----------------------------------

def test_the_wrapped_scores_are_the_rebuild_loops_own(no_fetching):  # noqa: F811
    names = {"AAA": rebuild.NameData("AAA", "AAA", _pit(1e9, 1.5e8, 1e8), _prices(50, 0.05), ("Technology / Software", "Software", "Aaa Inc")),
             "BBB": rebuild.NameData("BBB", "BBB", _pit(4e9, 2.0e8, 5e8), _prices(20, -0.004), ("Utilities", "Electric Utilities", "Co"))}
    rows, _ = rebuild.score_dates(names, [AS_OF])
    direct = rebuild.to_frame(rows).set_index("key")

    got = existing.score_names(_two(), AS_OF, market_cap="engine").set_index("key")

    for column in ("status", "score", "f_valuation", "f_growth", "f_profitability", "f_momentum"):
        assert list(got[column]) == list(direct[column]), column
    assert list(got["score_corrected"]) == list(got["score"]) and list(got["k"]) == [1.0, 1.0]
    assert got["score"].notna().all()                                  # the example does score: this is not a comparison of blanks


def test_the_market_cap_correction_scores_a_name_as_if_its_price_were_the_close_as_traded(no_fetching):  # noqa: F811
    # The close as traded is twice the close the engine reads (a two-for-one split AFTER the day halved the
    # adjusted price). Corrected: market cap, P/E, P/B and P/S double. That is the engine's own score of the
    # same name on prices twice as high, and momentum does not care about the level.
    halved = {"AAA": _handed("AAA", pit=_pit(1e9, 1.5e8, 1e8), frame=_prices(50, 0.05), raw_times=2.0)}
    doubled_frame = _prices(50, 0.05)
    doubled_frame[["open", "high", "low", "close"]] *= 2.0
    as_traded = {"AAA": _handed("AAA", pit=_pit(1e9, 1.5e8, 1e8), frame=doubled_frame)}

    got = existing.score_names(halved, AS_OF, market_cap="phase0").iloc[0]
    want = existing.score_names(as_traded, AS_OF, market_cap="engine").iloc[0]

    assert got["k"] == pytest.approx(2.0)
    assert got["f_valuation_corrected"] == want["f_valuation"] and got["score_corrected"] == want["score"]
    assert got["f_valuation"] != got["f_valuation_corrected"]           # and the engine's own figure is kept beside it
    assert got["f_momentum"] == want["f_momentum"]


def test_a_correction_smaller_than_rounding_is_not_applied(no_fetching):  # noqa: F811
    got = existing.score_names({"AAA": _handed("AAA", pit=_pit(1e9, 1.5e8, 1e8), frame=_prices(50, 0.05), raw_times=1.001)},
                               AS_OF, market_cap="phase0").iloc[0]

    assert got["k"] == 1.0 and got["score_corrected"] == got["score"]


def test_the_fixed_scaling_does_not_apply_a_split_the_count_already_stands_on(no_fetching):  # noqa: F811
    # Alphabet's case: the count for 31 March 2025, filed 10 May, is already on the basis after a
    # twenty-for-one split of 1 May (it is twenty times the count before it). Phase 0's registered
    # correction applies the split again; the fixed one does not.
    pit = _pit(1e9, 1.5e8, 1e8)
    pit["shares"][-2]["value"] = 20e8                                   # the fact for 2025-03-31, filed 2025-05-10
    name = {"AAA": _handed("AAA", pit=pit, frame=_prices(50, 0.05), splits=[(date(2025, 5, 1), 20.0)])}

    registered = existing.score_names(name, AS_OF, market_cap="phase0").iloc[0]
    fixed = existing.score_names(name, AS_OF, market_cap="phase0 fixed").iloc[0]

    assert registered["k"] == pytest.approx(20.0) and fixed["k"] == 1.0


def test_a_name_with_stale_prices_gets_no_correction_and_one_with_no_profile_is_left_out_and_named(no_fetching):  # noqa: F811
    old = _prices(50, 0.05)
    old = old[[day <= AS_OF - timedelta(days=500) for day in old.index]]
    names = {"OLD": _handed("OLD", pit=_pit(1e9, 1.5e8, 1e8), frame=old, raw_times=2.0),
             "NOSECTOR": _handed("NOSECTOR", pit=_pit(1e9, 1.5e8, 1e8), frame=_prices(50, 0.05), profile=None)}
    left_out: list[str] = []

    got = existing.score_names(names, AS_OF, market_cap="phase0", left_out=left_out)

    assert list(got["key"]) == ["OLD"] and got["k"].iloc[0] == 1.0
    assert left_out == ["NOSECTOR"]


def test_no_names_is_an_empty_table_with_the_columns():
    got = existing.score_names({}, AS_OF, market_cap="engine")

    assert got.empty and list(got.columns) == list(existing.COLUMNS)


def test_an_unknown_market_cap_is_an_error():
    with pytest.raises(ValueError, match="market cap"):
        existing.score_names({}, AS_OF, market_cap="today's")


# --- the panel a feature is handed ------------------------------------------------------------------

class _Source:
    """Hands over a name with one bar a day up to the as-of day: enough to see what a view lets through."""

    def __init__(self):
        self.asked: list[tuple] = []

    def name(self, key, as_of, entry):
        self.asked.append((key, as_of))
        days = [d for d in pd.bdate_range("2025-01-01", "2025-12-31").date if d <= as_of]
        return loader.hand_over(key=key, ticker=key, as_of=as_of, cik=None, pit={}, closes=pd.Series(range(len(days)), index=days, dtype="float64"),
                                raw={}, splits=[], profile=("Utilities", None, key))


MONTHS = [Month("2025-05", date(2025, 4, 30), date(2025, 5, 1)), Month("2025-06", date(2025, 5, 30), date(2025, 6, 2)),
          Month("2025-07", date(2025, 6, 30), date(2025, 7, 1))]


def _panel(**given) -> interface.Panel:
    table = pd.DataFrame({"date": [date(2025, 5, 15), date(2025, 6, 15)], "key": ["AAA", "AAA"], "value": [1.0, 2.0]})
    return interface.Panel(_Source(), MONTHS, {"2025-05": ["AAA"], "2025-06": ["AAA", "BBB"], "2025-07": ["AAA", "BBB"]},
                           universe="sp500", tables={"surprises": table}, **given)


def test_a_view_hands_over_a_month_of_names_as_of_its_day():
    view = _panel().at(date(2025, 5, 30))

    assert (view.as_of, view.month.label, view.keys()) == (date(2025, 5, 30), "2025-06", ["AAA", "BBB"])
    assert view.name("BBB").prices.index[-1] == date(2025, 5, 30)


def test_a_view_may_look_back_at_an_earlier_month_and_never_forward():
    view = _panel().at(date(2025, 5, 30))

    assert view.name("AAA", on=date(2025, 4, 30)).as_of == date(2025, 4, 30)
    with pytest.raises(interface.Lookahead, match="2025-06-30"):
        view.name("AAA", on=date(2025, 6, 30))
    with pytest.raises(interface.Lookahead, match="2025-06-30"):
        view.at(date(2025, 6, 30))


def test_a_view_on_a_day_that_is_not_a_scoring_day_is_an_error():
    with pytest.raises(KeyError, match="2025-05-29"):
        _panel().at(date(2025, 5, 29))


def test_a_table_is_handed_over_only_up_to_the_day():
    view = _panel().at(date(2025, 5, 30))

    assert list(view.table("surprises")["value"]) == [1.0]
    assert list(view.table("surprises", upto=date(2025, 5, 1))["value"]) == []
    with pytest.raises(interface.Lookahead, match="surprises"):
        view.table("surprises", upto=date(2025, 6, 30))
    with pytest.raises(KeyError, match="nothing"):
        view.table("nothing")


# --- new data comes in as a table dated by the day it became public (the owner, 14 Dec 2026, his ruling 6.1 on report 01a) ---
# "New data comes in as a panel table with a "date" column, the day it became public, and a feature reads it only through
# view.table." Measured before the change: a date that is not a plain day (a pandas Timestamp, a datetime, a blank, text)
# made view.table raise a TypeError only when a feature first read the table. The panel now refuses such a table when it
# is made, before any feature runs.

@pytest.mark.parametrize("dates, says", [
    ([pd.Timestamp("2025-05-15")], "Timestamp"),
    ([datetime(2025, 5, 15, 9, 30)], "datetime"),
    ([None], "None"),
    ([pd.NaT], "NaT"),
    (["2025-05-15"], "'2025-05-15'"),
], ids=["a Timestamp", "a datetime", "None", "NaT", "text"])
def test_a_table_whose_date_is_not_a_day_is_refused_when_the_panel_is_made(dates, says):
    table = pd.DataFrame({"date": pd.Series(dates, dtype="object"), "key": ["AAA"], "value": [1.0]})

    with pytest.raises(ValueError, match="surprises") as refused:
        interface.Panel(_Source(), MONTHS, {"2025-05": ["AAA"]}, universe="sp500", tables={"surprises": table})

    assert says in str(refused.value) and "the day it became public" in str(refused.value)


def test_a_table_with_no_date_column_or_that_is_not_a_frame_is_refused_when_the_panel_is_made():
    with pytest.raises(ValueError, match='"date" column'):
        interface.Panel(_Source(), MONTHS, {"2025-05": ["AAA"]}, universe="sp500",
                        tables={"surprises": pd.DataFrame({"day": [date(2025, 5, 15)], "value": [1.0]})})
    with pytest.raises(TypeError, match="surprises"):
        interface.Panel(_Source(), MONTHS, {"2025-05": ["AAA"]}, universe="sp500", tables={"surprises": [{"date": date(2025, 5, 15)}]})


def test_an_empty_table_with_a_date_column_is_taken():
    panel = interface.Panel(_Source(), MONTHS, {"2025-05": ["AAA"]}, universe="sp500",
                            tables={"surprises": pd.DataFrame({"date": pd.Series([], dtype="object"), "value": []})})

    assert len(panel.at(date(2025, 4, 30)).table("surprises")) == 0


# The owner, 20 Dec 2026, his ruling 2d on report 01c: "the view holds a copy cut at its day, with no way back to the panel."

def _held(thing, seen=None) -> list:
    """Everything reachable from a view: its attributes, the items of its dicts, lists and tuples, and what its functions
    close over. A source of names is the end of the road: it is asked for one name on one day."""
    seen = {} if seen is None else seen
    if id(thing) in seen or isinstance(thing, (str, int, float, date, _Source, pd.DataFrame, Month, type)) or thing is None:
        seen.setdefault(id(thing), thing)
        return list(seen.values())
    seen[id(thing)] = thing
    parts = list(getattr(thing, "__dict__", {}).values()) + [cell.cell_contents for cell in getattr(thing, "__closure__", None) or ()]
    parts += [part for pair in thing.items() for part in pair] if isinstance(thing, dict) else list(thing) if isinstance(thing, (list, tuple)) else []
    for part in parts:
        _held(part, seen)
    return list(seen.values())


def test_nothing_a_view_holds_is_dated_after_its_day_and_the_panel_is_not_there():
    panel = _panel()
    panel.at(date(2025, 6, 30)).name("AAA")                              # a later day has been through the panel first
    panel.at(date(2025, 6, 30)).remember("later", lambda: "worked out for a later day")

    held = _held(panel.at(date(2025, 5, 30)))

    assert not [thing for thing in held if isinstance(thing, interface.Panel)]
    assert [list(frame["date"]) for frame in held if isinstance(frame, pd.DataFrame)] == [[date(2025, 5, 15)]]
    assert sorted(month.label for month in held if isinstance(month, Month)) == ["2025-05", "2025-06"]
    plain = [thing for thing in held if isinstance(thing, (str, date))]
    assert "2025-05" in plain and date(2025, 5, 30) in plain             # the walk does reach them
    assert not {"2025-07", "worked out for a later day", date(2025, 6, 30)} & set(plain)


@pytest.mark.parametrize("reach", [lambda view: view._panel.tables["surprises"], lambda view: view._panel.at(date(2025, 6, 30))],
                         ids=["X11: the panel's whole table", "X13: a later view from the panel"])
def test_a_feature_that_reaches_for_the_panel_behind_its_view_gets_an_error(reach):
    label = interface.Label(id="LEAK", workstream="ws-00", inputs=("surprises",), lag_rule="none", expected_sign=None, literature_ref="")

    with pytest.raises(AttributeError, match="_panel"):
        interface.Feature(label, lambda view, as_of: pd.Series({"AAA": float(len(reach(view)))})).values(_panel().at(date(2025, 5, 30)))


def test_what_a_feature_does_to_a_table_it_was_handed_changes_neither_the_panel_nor_the_next_reading():
    panel = _panel()
    view = panel.at(date(2025, 6, 30))

    view.table("surprises")["value"] = 0.0
    view._tables["surprises"]["value"] = 0.0                             # even the view's own copy, written on by hand

    assert list(panel.tables["surprises"]["value"]) == [1.0, 2.0] and list(panel.at(date(2025, 6, 30)).table("surprises")["value"]) == [1.0, 2.0]


def test_an_earlier_view_made_from_a_view_is_cut_at_its_own_day():
    earlier = _panel().at(date(2025, 6, 30)).at(date(2025, 5, 30))

    assert (earlier.month.label, earlier.keys(), len(earlier.table("surprises"))) == ("2025-06", ["AAA", "BBB"], 1)
    with pytest.raises(interface.Lookahead, match="2025-06-30"):
        earlier.at(date(2025, 6, 30))
    with pytest.raises(KeyError, match="2025-05-29"):
        earlier.at(date(2025, 5, 29))


def test_a_day_the_panel_was_told_to_forget_is_loaded_afresh():
    panel = _panel()
    view = panel.at(date(2025, 5, 30))
    view.name("AAA"), view.remember("costly", lambda: 7)

    panel.forget(date(2025, 5, 30))

    panel.at(date(2025, 5, 30)).name("AAA")
    assert panel.source.asked == [("AAA", date(2025, 5, 30))] * 2 and panel.at(date(2025, 5, 30)).remember("costly", lambda: 8) == 8


def test_a_name_is_loaded_once_a_month_however_many_features_ask():
    panel = _panel()
    one, two = panel.at(date(2025, 5, 30)), panel.at(date(2025, 5, 30))

    one.name("AAA"), two.name("AAA"), one.name("AAA")

    assert panel.source.asked == [("AAA", date(2025, 5, 30))]


def test_something_worked_out_once_for_a_day_is_remembered_for_the_next_feature():
    panel = _panel()
    calls = []

    for _ in range(3):
        panel.at(date(2025, 5, 30)).remember("costly", lambda: calls.append(1) or 7)

    assert calls == [1] and panel.at(date(2025, 4, 30)).remember("costly", lambda: 8) == 8      # another day: worked out afresh


# --- a feature and its label --------------------------------------------------------------------------

def test_a_feature_needs_every_part_of_its_label():
    label = dict(id="WS06-MOM", workstream="ws-06", inputs=("prices",), lag_rule="the close of the as-of day", expected_sign=1,
                 literature_ref="Jegadeesh and Titman (1993)")
    interface.Label(**label)

    for part, bad in (("id", ""), ("workstream", ""), ("inputs", ()), ("lag_rule", ""), ("expected_sign", 2)):
        with pytest.raises(ValueError, match=part):
            interface.Label(**{**label, part: bad})


def test_a_features_values_are_checked_as_they_come_back():
    label = interface.Label(id="X", workstream="ws-00", inputs=("prices",), lag_rule="none", expected_sign=None, literature_ref="")
    view = _panel().at(date(2025, 5, 30))
    good = interface.Feature(label, lambda panel, as_of: pd.Series({"AAA": 1.0, "BBB": float("nan")}))
    stranger = interface.Feature(label, lambda panel, as_of: pd.Series({"AAA": 1.0, "ZZZ": 2.0}))
    not_a_series = interface.Feature(label, lambda panel, as_of: {"AAA": 1.0})

    assert dict(good.values(view).dropna()) == {"AAA": 1.0}
    with pytest.raises(ValueError, match="ZZZ"):
        stranger.values(view)
    with pytest.raises(TypeError, match="Series"):
        not_a_series.values(view)


def test_a_feature_that_reads_past_its_day_gets_an_error_not_a_value():
    # Gate check P1-G4.
    label = interface.Label(id="LEAK", workstream="ws-00", inputs=("prices",), lag_rule="none", expected_sign=None, literature_ref="")
    leak = interface.Feature(label, lambda panel, as_of: pd.Series(
        {key: panel.name(key, on=date(2025, 6, 30)).prices["close"].iloc[-1] for key in panel.keys()}))

    with pytest.raises(interface.Lookahead):
        leak.values(_panel().at(date(2025, 5, 30)))


# --- the four factors as features ---------------------------------------------------------------------

class _Real:
    def name(self, key, as_of, entry):
        return {"AAA": _handed("AAA", pit=_pit(1e9, 1.5e8, 1e8), frame=_prices(50, 0.05), raw_times=2.0, as_of=as_of,
                               profile=("Technology / Software", "Software", "Aaa Inc")),
                "BBB": _handed("BBB", pit=_pit(4e9, 2.0e8, 5e8), frame=_prices(20, -0.004), as_of=as_of)}[key]


def test_the_four_factors_and_the_composite_are_features_that_give_the_engines_scores(no_fetching):  # noqa: F811
    panel = interface.Panel(_Real(), [Month("2025-06", AS_OF, ENTRY)], {"2025-06": ["AAA", "BBB"]}, universe="sp500")
    table = existing.score_names({key: _Real().name(key, AS_OF, ENTRY) for key in ("AAA", "BBB")}, AS_OF, market_cap="phase0").set_index("key")

    features = existing.features("phase0")

    assert sorted(features) == ["composite", "growth", "momentum", "profitability", "valuation"]
    for name, column in (("composite", "score_corrected"), ("valuation", "f_valuation_corrected"), ("growth", "f_growth"),
                         ("profitability", "f_profitability"), ("momentum", "f_momentum")):
        got = features[name].values(panel.at(AS_OF))
        assert dict(got) == dict(table[column]), name
        assert features[name].label.workstream == "ws-00" and features[name].label.expected_sign == 1


def test_the_existing_scores_own_features_are_told_by_the_feature_itself_not_by_its_name():
    """The owner, 12 Dec 2026: "The other purposes accept only the existing score's own features (features/existing); any
    other feature under another purpose is refused, so no new feature can skip the registry." A feature that only
    carries an existing feature's label is not one of them."""
    import pandas as pd

    made = existing.features("phase0 fixed")
    again = existing.features("engine")
    copy = interface.Feature(made["valuation"].label, lambda view, as_of: pd.Series(0.0, index=view.keys()))

    assert all(existing.is_own(feature) for feature in (*made.values(), *again.values()))
    assert not existing.is_own(copy)
    assert not existing.is_own(interface.Feature(made["composite"].label, made["composite"].compute))    # put together again by hand
    assert not existing.is_own("WS00-COMPOSITE-engine")


def test_the_platforms_version_reads_the_engines_own_market_cap(no_fetching):  # noqa: F811
    panel = interface.Panel(_Real(), [Month("2025-06", AS_OF, ENTRY)], {"2025-06": ["AAA", "BBB"]}, universe="sp500")
    table = existing.score_names({key: _Real().name(key, AS_OF, ENTRY) for key in ("AAA", "BBB")}, AS_OF, market_cap="engine").set_index("key")

    got = existing.features("engine")["valuation"].values(panel.at(AS_OF))

    assert dict(got) == dict(table["f_valuation"])
    assert got["AAA"] != existing.features("phase0")["valuation"].values(panel.at(AS_OF))["AAA"]


def test_the_five_features_score_a_month_once_between_them(no_fetching, monkeypatch):  # noqa: F811
    panel = interface.Panel(_Real(), [Month("2025-06", AS_OF, ENTRY)], {"2025-06": ["AAA", "BBB"]}, universe="sp500")
    calls = []
    real = existing.score_names
    monkeypatch.setattr(existing, "score_names", lambda *args, **kwargs: calls.append(1) or real(*args, **kwargs))

    for feature in existing.features("phase0").values():
        feature.values(panel.at(AS_OF))

    assert calls == [1]


def test_the_bars_counted_for_a_name_are_the_rows_the_engines_momentum_is_handed(no_fetching, monkeypatch):  # noqa: F811
    """WS00-H2016, "momentum missing" (the owner, 10 Dec 2026: "fewer than 253 bars handed to the engine"). h2016.bars_handed must
    count exactly the rows the engine's own momentum function receives through the wrapped scoring. Measured on the engine's
    own call, which still runs; not believed."""
    from engine import screener
    from research.lab import h2016

    seen = []
    real = screener._compute_momentum_raw
    monkeypatch.setattr(screener, "_compute_momentum_raw", lambda frame: seen.append(len(frame)) or real(frame))
    short = _prices(20, -0.004)
    short = short[[day >= date(2025, 1, 2) for day in short.index]]              # under a year of bars by the score day
    names = {"AAA": _handed("AAA", pit=_pit(1e9, 1.5e8, 1e8), frame=_prices(50, 0.05), profile=("Technology / Software", "Software", "Aaa Inc")),
             "BBB": _handed("BBB", pit=_pit(4e9, 2.0e8, 5e8), frame=short)}

    table = existing.score_names(names, AS_OF, market_cap="engine").set_index("key")

    counted = {key: h2016.bars_handed(got.prices, AS_OF) for key, got in names.items()}
    assert sorted(seen) == sorted(counted.values())
    assert counted["BBB"] < h2016.TWELVE_MONTH_BARS <= counted["AAA"] < len(names["AAA"].prices)     # the look-back cuts AAA's bars
    assert table["f_momentum"].notna().all()                                     # BBB has a momentum score all the same: the fallback
