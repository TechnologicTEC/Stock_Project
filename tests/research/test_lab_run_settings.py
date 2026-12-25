"""A run's settings for either index (the owner, 12 Dec 2026: "build the module that makes a run's settings for either
index, tests first, before Phase 2; the evaluate-factor skill uses it."). What the harness takes for one index: the
months, the members, the loader, the sectors and the market caps, and a Config from them. Made-up tables only."""
import copy
import dataclasses
import hashlib
import json
from datetime import date

import pandas as pd
import pytest

from research.lab import calendar, harness, prices, returns, run_settings
from research.lab.features import interface

DAYS = list(pd.bdate_range("2021-08-02", "2024-09-30").date)
GRID = {month.label: month for month in calendar.month_grid(DAYS, first="2021-09")}
LABELS = ["2021-09", "2021-10", "2021-11", "2024-05", "2024-06"]       # two of discovery, two of validation, one of the lockbox


def _tables(tmp_path, index: str = "sp500", *, members=("AAA", "BBB"), labels=LABELS, drop_universe=(), sector=("Tech", None), cap=(2.0e9, float("nan"))):
    rows, facts = [], []
    for label in labels:
        month = GRID[label]
        for i, key in enumerate(members):
            rows.append({"month": label, "as_of": month.as_of, "entry": month.entry, "universe": index, "key": key})
            if (label, key) not in drop_universe:
                facts.append({"month": label, "ticker": key, "universe": index, "sector": sector[i % len(sector)], "market_cap": cap[i % len(cap)],
                              "share_count_source": "cover page", "share_count_age_days": 30.0})
    membership, universe = tmp_path / f"membership_monthly_{index}.parquet", tmp_path / f"universe_{index}.parquet"
    pd.DataFrame(rows).to_parquet(membership)
    pd.DataFrame(facts).to_parquet(universe)
    return membership, universe


def _read(tmp_path, index: str = "sp500", **how):
    membership, universe = _tables(tmp_path, index, **how)
    return run_settings.read(index, membership=membership, universe=universe, trading_days=DAYS, files=None,
                             no_return=frozenset({("AAA", index, "2021-10")}))


def test_the_months_and_members_of_the_index_asked_for_are_read(tmp_path):
    got = _read(tmp_path, "sp400")

    assert got.index == "sp400" and got.days == DAYS
    assert [month.label for month in got.months] == LABELS and got.months[0] == GRID["2021-09"]
    assert got.members == {label: ["AAA", "BBB"] for label in LABELS}
    assert got.no_return == frozenset({("AAA", "sp400", "2021-10")})


def test_a_sector_that_is_not_known_and_a_market_cap_that_is_not_there_are_left_out_not_filled_in(tmp_path):
    got = _read(tmp_path)

    assert got.sectors == {(label, "AAA"): "Tech" for label in LABELS}             # BBB's sector is not known: no entry, no default
    assert got.market_caps == {(label, "AAA"): 2.0e9 for label in LABELS}          # BBB has no market cap: no entry


def test_an_index_the_lab_does_not_have_is_refused(tmp_path):
    membership, universe = _tables(tmp_path)

    with pytest.raises(ValueError, match="sp600"):
        run_settings.read("sp600", membership=membership, universe=universe, trading_days=DAYS, files=None)


def test_a_table_of_another_index_is_refused(tmp_path):
    membership, universe = _tables(tmp_path, "sp400")

    with pytest.raises(ValueError, match="sp400"):
        run_settings.read("sp500", membership=membership, universe=universe, trading_days=DAYS, files=None)


def test_a_month_that_is_not_the_calendars_is_an_error(tmp_path):
    membership, universe = _tables(tmp_path)
    table = pd.read_parquet(membership)
    table.loc[table["month"] == "2021-10", "entry"] = date(2021, 10, 5)             # the calendar's entry day is 1 October
    table.to_parquet(membership)

    with pytest.raises(ValueError, match="2021-10"):
        run_settings.read("sp500", membership=membership, universe=universe, trading_days=DAYS, files=None)


def test_a_month_the_calendar_does_not_reach_yet_is_kept_as_the_table_has_it(tmp_path):
    """The membership table holds the month entered on 1 December 2026 while the price files, and so the calendar,
    end on 30 November. gate_checks.World keeps such a month (it holds only the months the calendar HAS to the
    calendar's days), and so does this: the harness drops a month whose hold is not finished, with the reason.
    Found by the module's check on the real tables, which stopped on its first attempt (12 Dec 2026)."""
    membership, universe = _tables(tmp_path)
    for path, column in ((membership, "key"), (universe, "ticker")):
        table = pd.read_parquet(path)
        more = table[table["month"] == "2024-06"].copy()
        more["month"] = "2024-10"
        if column == "key":
            more["as_of"], more["entry"] = date(2024, 9, 30), date(2024, 10, 1)
        pd.concat([table, more], ignore_index=True).to_parquet(path)

    got = run_settings.read("sp500", membership=membership, universe=universe, trading_days=DAYS, files=None)

    assert "2024-10" not in GRID                                                   # the calendar ends on 30 September 2024
    assert got.months[-1] == calendar.Month("2024-10", date(2024, 9, 30), date(2024, 10, 1))
    assert [month.label for month in got.months_in("lockbox")] == ["2024-06", "2024-10"]


def test_a_member_month_with_no_row_of_the_universe_table_is_an_error_not_a_name_with_no_sector(tmp_path):
    membership, universe = _tables(tmp_path, drop_universe={("2021-11", "BBB")})

    with pytest.raises(ValueError, match="1 member month"):
        run_settings.read("sp500", membership=membership, universe=universe, trading_days=DAYS, files=None)


def test_the_months_handed_out_are_discovery_and_validation_and_the_lockbox_only_when_asked_by_name(tmp_path):
    got = _read(tmp_path)

    assert [month.label for month in got.months_in()] == ["2021-09", "2021-10", "2021-11", "2024-05"]
    assert [month.label for month in got.months_in("discovery")] == ["2021-09", "2021-10"]
    assert [month.label for month in got.months_in("validation")] == ["2021-11", "2024-05"]
    assert [month.label for month in got.months_in("lockbox")] == ["2024-06"]
    with pytest.raises(ValueError, match="holdout"):
        got.months_in("holdout")


def test_a_config_is_what_the_harness_takes_for_that_index(tmp_path):
    got = _read(tmp_path, "sp400")
    months = got.months_in("validation")

    # a seed and a Tier B switch by hand are the lead's purposes' only since 12 Dec 2026: under "new_feature" the harness
    # refuses both and takes them from the registry (test_lab_harness_registry.py)
    config = got.config(months, purpose="existing_score", noise_seed=[26121299, 1], tier_b=True, run={"note": "a test"})

    assert isinstance(config, harness.Config) and isinstance(config.panel, interface.Panel)
    assert config.panel.universe == "sp400" and config.panel.members == {"2021-11": ["AAA", "BBB"], "2024-05": ["AAA", "BBB"]}
    assert config.months == months and config.trading_days == DAYS and config.purpose == "existing_score"
    assert config.horizons == returns.HORIZONS and config.sectors == got.sectors and config.market_caps == got.market_caps
    assert config.no_return == got.no_return and config.load_name == got.load_name
    assert (config.noise_seed, config.tier_b, config.run, config.controls) == ([26121299, 1], True, {"note": "a test"}, {})
    assert harness.costs_for(config.panel.universe) == (20.0, 10.0)                # the index's own registered cost goes with it


def test_a_config_for_the_leads_purposes_takes_the_runs_own_holds_controls_and_source(tmp_path):
    """Under the lead's purposes only, since 14 Dec 2026: under "new_feature" each is refused (below)."""
    got = _read(tmp_path)
    control = interface.Feature(interface.Label(id="C", workstream="ws-00", inputs=("prices",), lag_rule="none", expected_sign=1, literature_ref="none"),
                                lambda view, as_of: pd.Series(dtype=float))
    source = object()

    config = got.config(got.months_in("discovery"), purpose="existing_score", horizons=(21,), controls={"size": control}, source=source)

    assert config.horizons == (21,) and config.controls == {"size": control} and config.panel.source is source
    assert config.noise_seed is None and config.tier_b is False
    assert config.registry_folder is None                                         # the working copy's own registry


def test_a_new_features_config_passes_nothing_the_harness_takes_from_the_registry(tmp_path):
    """The skill's call: settings.config(settings.months_in(), purpose="new_feature", source=settings.source()). It
    leaves the seed, the Tier B switch and the sizes of noise as the harness's own defaults, which is what the harness
    asks of a new feature's run; the registry is the working copy's own; and it carries the settings it was made from."""
    got = _read(tmp_path)

    config = got.config(got.months_in(), purpose="new_feature")

    defaults = {field.name: field.default for field in dataclasses.fields(harness.Config)}
    assert all(getattr(config, part) == defaults[part] for part in harness.BY_HAND)
    assert config.registry_folder is None and config.settings is got and config.horizons == returns.HORIZONS


# --- under "new_feature", exactly what run_settings makes (the owner, 14 Dec 2026, his ruling on 6.2, 4.3, 4.2, 1.3, 6.7) ---
# "Under "new_feature" a run's Config is exactly what run_settings makes: the protocol's months (months_in()), the four
# holds, a step of 21, the default minimum of names, and the working copy's own registry folder, control result, SPY
# closes, factor table, sectors, market caps and loader. Anything else is refused, not stamped."

@pytest.mark.parametrize("given", [{"horizons": (21,)}, {"horizons": (63, 21, 126, 252)}, {"controls": {}}, {"noise_seed": 41}, {"tier_b": True},
                                   {"run": {"note": "a test"}}, {"registry": "ws-00.yaml"}, {"spy_closes": pd.Series([1.0])},
                                   {"factor_days": {}}, {"factor_source": {"downloaded_utc": "2026-01-01T00:00:00+00:00"}},
                                   {"registry_folder": "registry"}, {"source": object()}], ids=lambda given: next(iter(given)))
def test_under_new_feature_a_config_refuses_anything_passed_by_hand(tmp_path, given):
    got = _read(tmp_path)

    with pytest.raises(harness.NotTheLabsSettings, match=next(iter(given))):
        got.config(got.months_in(), purpose="new_feature", **given)


def test_under_new_feature_a_config_is_made_on_the_protocols_months_alone(tmp_path):
    got = _read(tmp_path)

    for months in (got.months_in("discovery"), got.months_in("validation"), got.months_in()[1:], got.months):
        with pytest.raises(harness.NotTheLabsSettings, match="months"):
            got.config(months, purpose="new_feature")


def test_only_for_index_makes_the_labs_own_settings(tmp_path, monkeypatch):
    membership, universe = _tables(tmp_path)
    market = tmp_path / "SPY.jsonl"
    market.write_text("\n".join(json.dumps({"date": day.isoformat()}) for day in DAYS) + "\n", encoding="utf-8")
    monkeypatch.setattr(run_settings, "default_tables", lambda index: {"membership": membership, "universe": universe, "market_days": market})
    monkeypatch.setattr(prices, "default_files", lambda: object())
    monkeypatch.setattr(prices, "last_price_day", lambda given: DAYS[-1])
    monkeypatch.setattr(prices, "default_no_return_months", lambda: set())

    made = run_settings.for_index("sp500")
    assert made.labs_own is True and made.is_the_labs_own()
    assert _read(tmp_path).labs_own is False and not _read(tmp_path).is_the_labs_own()
    # "the lab's own object; a copy refused" (the owner, 14 Dec 2026), a copy of the whole object too (20 Dec 2026, 2c)
    for another in (copy.copy(made), copy.deepcopy(made), dataclasses.replace(made)):
        assert not another.is_the_labs_own()


def test_the_settings_carry_a_digest_of_the_membership_table_they_were_read_from(tmp_path):
    """The owner, 20 Dec 2026, 2c: "The report prints a digest of the membership table it ran on.\""""
    got = _read(tmp_path)
    path = tmp_path / "membership_monthly_sp500.parquet"

    assert got.membership_table == {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def test_two_readings_of_the_same_files_do_not_differ_and_any_change_is_named(tmp_path):
    given = _read(tmp_path)

    assert run_settings.differs(given, _read(tmp_path)) == []

    given.months, given.sectors = given.months[1:], {}
    named = [text.split(" (")[0] for text in run_settings.differs(given, _read(tmp_path))]
    assert named == ["months", "sectors"]


def test_a_month_that_is_not_one_of_the_indexs_is_refused_by_a_config(tmp_path):
    got = _read(tmp_path)
    stranger = calendar.Month("2022-03", date(2022, 2, 28), date(2022, 3, 1))

    with pytest.raises(ValueError, match="2022-03"):
        got.config([stranger], purpose="new_feature")


def test_a_name_is_loaded_through_the_price_door_once_and_one_the_door_cannot_load_is_kept_with_the_reason(tmp_path, monkeypatch):
    got = _read(tmp_path)
    asked = []

    def door(key, files, **more):
        asked.append((key, files, more))
        if key == "BBB":
            raise ValueError("BBB: a ruling was made on a step the file does not hold")
        return [{"closes": pd.Series([1.0]), "ends": "end of the bars", "link": None, "piece": "first", "why": ""}]

    monkeypatch.setattr(prices, "stretches_for", door)

    assert len(got.load_name("AAA")) == 1 and got.load_name("AAA") is got.load_name("AAA")
    assert got.load_name("BBB") == [] and got.load_name("BBB") == []
    assert [key for key, _, _ in asked] == ["AAA", "BBB"]                          # each name once
    assert got.not_loaded == {"BBB": "ValueError: BBB: a ruling was made on a step the file does not hold"}


def test_a_name_with_no_price_file_is_kept_with_that_reason_and_a_config_hands_the_record_on(tmp_path, monkeypatch):
    """The owner, 14 Dec 2026, 4.6: "Every report lists the names the door refused, with the reasons; under "new_feature"
    any reason but "no price file" stops the run." The door gives [] for a name with no price file
    (research.lab.prices.stretches_for); that is kept as its reason, beside the errors."""
    got = _read(tmp_path)
    monkeypatch.setattr(prices, "stretches_for", lambda key, files, **more: [])

    assert got.load_name("AAA") == []
    assert got.not_loaded == {"AAA": "no price file"} and harness.NO_PRICE_FILE == "no price file"
    for purpose in ("new_feature", "existing_score"):
        assert got.config(got.months_in(), purpose=purpose).refused_names is got.not_loaded


def test_the_source_for_features_is_the_labs_own_with_its_corrected_company_numbers(tmp_path, monkeypatch):
    """What a feature that reads prices or filings is handed a name through (research.lab.loader.Lab): SEC's current
    ticker file, then the lab's own tables of past and new members over it, the earlier companies, and the changes
    of number ruled "carried on". The tables are the lab's committed ones; only SEC's file is made up here."""
    from research.lab import loader, paths

    (tmp_path / "raw" / "edgar").mkdir(parents=True)
    (tmp_path / "raw" / "edgar" / "company_tickers.json").write_text(
        json.dumps({"0": {"ticker": "aaa", "cik_str": 123, "title": "A"}, "1": {"ticker": "BFH", "cik_str": 999, "title": "B"}}), encoding="utf-8")
    monkeypatch.setenv("RESEARCH_DATA_ROOT", str(tmp_path))
    made = []

    class Recorded:
        def __init__(self, files, **given):
            self.files, self.given = files, given
            made.append(self)

    monkeypatch.setattr(loader, "Lab", Recorded)
    membership, universe = _tables(tmp_path)
    files = object()
    got = run_settings.read("sp500", membership=membership, universe=universe, trading_days=DAYS, files=files)

    source = got.source()

    assert source is got.source() and len(made) == 1                               # made once
    assert source.files is files
    today = source.given["today"]
    assert today["AAA"] == "0000000123"                                            # SEC's current file
    assert today["BFH"] == "0001101215"                                            # a past member: the lab's own table wins
    assert today["ADT"] == "0001546640"                                            # a member new to the lab in 2016-2021
    assert isinstance(source.given["earlier"], dict) and isinstance(source.given["carried"], set)
    assert source.given["facts_of"]("0000000123") is None                          # no facts file held: None, not an error
    assert source.given["profile_of"]("AAA", "0000000123") is None                 # the lab's sector is the universe table's, not a profile
    assert paths.data_root() == tmp_path


def test_the_labs_own_tables_are_named_for_the_index(tmp_path, monkeypatch):
    monkeypatch.setenv("RESEARCH_DATA_ROOT", str(tmp_path))

    got = run_settings.default_tables("sp400")

    assert got["membership"] == tmp_path / "panels" / "phase1" / "membership_monthly_sp400.parquet"
    assert got["universe"] == tmp_path / "panels" / "phase1" / "universe_sp400.parquet"
    with pytest.raises(ValueError, match="sp600"):
        run_settings.default_tables("sp600")


def test_the_labs_own_settings_are_read_from_the_labs_own_tables_and_calendar(tmp_path, monkeypatch):
    """for_index: the tables named for the index, the market's days ended at the last day any price file has a bar
    for, the lab's price files and its months ruled to have no return."""
    membership, universe = _tables(tmp_path)
    spy = tmp_path / "SPY.jsonl"
    spy.write_text("\n".join(json.dumps({"date": day.isoformat()}) for day in DAYS + [date(2024, 10, 1)]) + "\n", encoding="utf-8")
    files = object()
    monkeypatch.setattr(run_settings, "default_tables", lambda index: {"membership": membership, "universe": universe, "market_days": spy})
    monkeypatch.setattr(prices, "default_files", lambda: files)
    monkeypatch.setattr(prices, "last_price_day", lambda given: DAYS[-1])
    monkeypatch.setattr(prices, "default_no_return_months", lambda: {("AAA", "sp500", "2021-10")})

    got = run_settings.for_index("sp500")

    assert got.files is files and got.days == DAYS                                 # 1 October 2024 is past the last price day
    assert [month.label for month in got.months] == LABELS and got.no_return == frozenset({("AAA", "sp500", "2021-10")})
    assert got.control_table is None and got.config(got.months_in(), purpose="existing_score").controls == {}   # none named: none handed


# --- the controls (the owner, 12 Dec 2026, session 3): "run_settings hands it to every run" ---------------------------------

def _control_table(tmp_path, index: str = "sp500", labels=LABELS, members=("AAA", "BBB")) -> tuple:
    """A made-up control table for the months and members of `_tables`, written as the lab writes its own, with the
    result file that names it."""
    from research.lab import controls

    rows = [{"universe": index, "month": label, "date": GRID[label].as_of.isoformat(), "key": key, "ticker": key, "status": "scored",
             "sector_bucket": "General", "profile_source": "made up", "valuation": 0.1 * (i + 1), "growth": 0.2, "profitability": 0.3,
             "momentum": 0.4, "valuation_engine": 0.5} for label in labels for i, key in enumerate(members)]
    table = controls.with_commit([pd.DataFrame(rows, columns=list(controls.COLUMNS))], "abc123")
    path, result = tmp_path / "control_table.parquet", tmp_path / "control_table.json"
    result.write_text(json.dumps({"table": controls.write(table, path)}), encoding="utf-8")
    return path, result


def test_the_labs_own_tables_name_the_control_table_and_the_result_that_names_it(tmp_path, monkeypatch):
    from research.lab import controls

    monkeypatch.setenv("RESEARCH_DATA_ROOT", str(tmp_path))

    got = run_settings.default_tables("sp500")

    assert got["control_table"] == tmp_path / "panels" / "phase1" / "control_table.parquet" == controls.table_path()
    assert got["control_result"] == controls.RESULT and controls.RESULT.name == "control_table.json"
    assert controls.RESULT.parent.name == "results" and controls.RESULT.parent.parent.name == "phase-1"


def test_a_config_hands_the_four_controls_with_nothing_asked_under_every_purpose(tmp_path):
    membership, universe = _tables(tmp_path)
    table, result = _control_table(tmp_path)
    got = run_settings.read("sp500", membership=membership, universe=universe, trading_days=DAYS, files=None, control_table=table,
                            control_result=result)

    for purpose in ("new_feature", "existing_score"):
        config = got.config(got.months_in(), purpose=purpose)

        assert list(config.controls) == ["valuation", "growth", "profitability", "momentum"]
        view = config.panel.at(GRID["2021-11"].as_of)
        assert dict(config.controls["valuation"].values(view)) == {"AAA": pytest.approx(0.1), "BBB": pytest.approx(0.2)}
    assert got.controls() is got.controls()                                        # the table is read once


def test_a_run_for_the_leads_purposes_may_still_pass_controls_of_its_own_or_none(tmp_path):
    """Under the lead's purposes only, since 14 Dec 2026 (6.2): under "new_feature" controls passed by hand are refused."""
    membership, universe = _tables(tmp_path)
    table, result = _control_table(tmp_path)
    got = run_settings.read("sp500", membership=membership, universe=universe, trading_days=DAYS, files=None, control_table=table,
                            control_result=result)
    control = interface.Feature(interface.Label(id="C", workstream="ws-00", inputs=("prices",), lag_rule="none", expected_sign=1, literature_ref="none"),
                                lambda view, as_of: pd.Series(dtype=float))

    assert got.config(got.months_in(), purpose="existing_score", controls={}).controls == {}
    assert got.config(got.months_in(), purpose="existing_score", controls={"size": control}).controls == {"size": control}


def test_a_control_table_that_is_named_and_not_there_is_an_error_when_a_config_is_made(tmp_path):
    from research.lab import paths

    membership, universe = _tables(tmp_path)
    got = run_settings.read("sp500", membership=membership, universe=universe, trading_days=DAYS, files=None,
                            control_table=tmp_path / "control_table.parquet", control_result=tmp_path / "control_table.json")

    assert got.months_in()                                                         # the settings themselves are made without it
    with pytest.raises(paths.DataMissingError):
        got.config(got.months_in(), purpose="new_feature")


def test_the_labs_own_settings_carry_the_labs_control_table(tmp_path, monkeypatch):
    membership, universe = _tables(tmp_path)
    table, result = _control_table(tmp_path)
    spy = tmp_path / "SPY.jsonl"
    spy.write_text("\n".join(json.dumps({"date": day.isoformat()}) for day in DAYS) + "\n", encoding="utf-8")
    monkeypatch.setattr(run_settings, "default_tables", lambda index: {"membership": membership, "universe": universe, "market_days": spy,
                                                                       "control_table": table, "control_result": result})
    monkeypatch.setattr(prices, "default_files", lambda: object())
    monkeypatch.setattr(prices, "last_price_day", lambda given: DAYS[-1])
    monkeypatch.setattr(prices, "default_no_return_months", lambda: set())

    got = run_settings.for_index("sp500")

    assert (got.control_table, got.control_result) == (table, result)
    assert list(got.config(got.months_in(), purpose="new_feature").controls) == ["valuation", "growth", "profitability", "momentum"]


def test_the_source_for_scoring_the_existing_factors_carries_the_sector_profile_rule(tmp_path, monkeypatch):
    """`scoring_source`: the lab's own source, as `source` makes it, with the profile the engine scores a name on
    (research.lab.profiles) and the symbol to show. `source` itself still hands no profile."""
    from research.lab import loader, profiles

    (tmp_path / "raw" / "edgar").mkdir(parents=True)
    (tmp_path / "raw" / "edgar" / "company_tickers.json").write_text(json.dumps({"0": {"ticker": "aaa", "cik_str": 123, "title": "A"}}), encoding="utf-8")
    monkeypatch.setenv("RESEARCH_DATA_ROOT", str(tmp_path))
    made = []

    class Recorded:
        def __init__(self, files, **given):
            self.files, self.given = files, given
            made.append(self)

    class Rule:
        source = {}

        def __call__(self, key, cik):
            return ("Utilities", "Electric", f"{key} Co")

        def ticker_of(self, key):
            return key.split("@")[0]

    monkeypatch.setattr(loader, "Lab", Recorded)
    monkeypatch.setattr(profiles, "lab_rule", lambda: Rule())
    membership, universe = _tables(tmp_path)
    got = run_settings.read("sp500", membership=membership, universe=universe, trading_days=DAYS, files=object())

    scoring, plain = got.scoring_source(), got.source()

    assert scoring is got.scoring_source() and scoring is not plain and len(made) == 2
    assert scoring.given["profile_of"]("AAA", "0000000123") == ("Utilities", "Electric", "AAA Co")
    assert scoring.given["ticker_of"]("HR@2022-07-21") == "HR"
    assert plain.given["profile_of"]("AAA", "0000000123") is None
    assert scoring.given["today"] == plain.given["today"] and scoring.given["today"]["AAA"] == "0000000123"
    assert got.profile_rule.source == {}                                           # the rule the source was made with, for its `source`


# --- SPY's closes and the known factors (the owner, 12 Dec 2026, session 3): handed to every run, as the controls are -------

def _spy_files(tmp_path) -> tuple:
    """A made-up fully adjusted series for every day of DAYS, saved as the pull saves it, with the result that names
    it by its hash and says its check passed."""
    import hashlib

    path, result = tmp_path / "spy" / "all" / "SPY.json", tmp_path / "pull_spy.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"key": "SPY", "columns": ["date", "close"], "rows": [[day.isoformat(), 400.0 + i] for i, day in enumerate(DAYS)]}),
                    encoding="utf-8")
    result.write_text(json.dumps({"passes": True, "files": {"all": {"file": "SPY.json", "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}}}),
                      encoding="utf-8")
    return path, result


def _with_everything(tmp_path):
    from tests.research.test_lab_french import _folder

    membership, universe = _tables(tmp_path)
    spy_file, spy_result = _spy_files(tmp_path)
    french_folder, french_manifest = _folder(tmp_path)
    return run_settings.read("sp500", membership=membership, universe=universe, trading_days=DAYS, files=None, spy_file=spy_file,
                             spy_result=spy_result, french_folder=french_folder, french_manifest=french_manifest)


def test_the_labs_own_tables_name_spys_closes_and_the_french_files(tmp_path, monkeypatch):
    from research.lab import french, spy

    monkeypatch.setenv("RESEARCH_DATA_ROOT", str(tmp_path))

    got = run_settings.default_tables("sp400")

    assert got["spy_file"] == tmp_path / "raw" / "alpaca" / "spy" / "all" / "SPY.json" == spy.file("all")
    # The owner, 12 Dec 2026, session 4: the pull's own result did not pass and is not written over. A run is handed SPY's
    # closes from the NEW result, the check on the series with the ruled dividends taken out.
    assert got["spy_result"] == spy.SERIES_RESULT != spy.RESULT
    assert spy.SERIES_RESULT.name == "spy_series.json" and spy.SERIES_RESULT.parent.name == "results"
    assert got["french_folder"] == tmp_path / "raw" / "french" and got["french_manifest"] == french.MANIFEST


def test_the_settings_hand_spys_series_with_the_ruled_dividends_taken_out(tmp_path):
    from tests.research.test_lab_spy_series import DAYS as SPY_DAYS
    from tests.research.test_lab_spy_series import _saved

    _, came, path, _, result = _saved(tmp_path)
    membership, universe = _tables(tmp_path)
    got = run_settings.read("sp500", membership=membership, universe=universe, trading_days=DAYS, files=None, spy_file=path, spy_result=result)

    closes = got.spy_closes()

    assert closes[SPY_DAYS[0]] < came[SPY_DAYS[0]] and closes[SPY_DAYS[-1]] == came[SPY_DAYS[-1]]      # the ruled dividend is out of the earlier closes


def test_a_config_hands_spys_closes_and_the_known_factors_with_nothing_asked(tmp_path):
    from datetime import date as day

    got = _with_everything(tmp_path)

    config = got.config(got.months_in(), purpose="new_feature")

    assert list(config.spy_closes.index) == DAYS and config.spy_closes[DAYS[0]] == 400.0      # the fully adjusted closes, by day
    assert config.factor_days[day(2024, 1, 2)] == {"Mkt-RF": -0.67, "SMB": 0.02, "HML": -0.35, "RMW": 0.03, "CMA": 0.13, "Mom": 0.56}
    assert config.factor_source["downloaded_utc"] == "2026-12-07T22:49:43+00:00" and "revises past values" in config.factor_source["known_limit"]
    assert got.spy_closes() is got.spy_closes() and got.factors() is got.factors()             # each is read once


# --- the two tables the lab gives a feature (the owner, 23 Dec 2026, his ruling 7 on WS-06's places) ---------------------------

def _with_the_labs_tables(tmp_path):
    membership, universe = _tables(tmp_path)
    facts = pd.read_parquet(universe)
    facts["sic"] = ["3826" if key == "AAA" else None for key in facts["ticker"]]
    facts.to_parquet(universe)
    spy_file, spy_result = _spy_files(tmp_path)
    record = tmp_path / "feature_tables.json"
    record.write_text(json.dumps({"sic_codes": {"sp500": {"file": universe.name, "sha256": hashlib.sha256(universe.read_bytes()).hexdigest()}}}),
                      encoding="utf-8")
    return run_settings.read("sp500", membership=membership, universe=universe, trading_days=DAYS, files=None, spy_file=spy_file,
                             spy_result=spy_result, feature_tables_result=record)


def test_the_settings_hand_the_two_ready_made_tables_by_name(tmp_path):
    got = _with_the_labs_tables(tmp_path)

    tables = got.lab_tables("sic_codes", "spy_closes")

    assert list(tables) == ["sic_codes", "spy_closes"]
    assert tables["sic_codes"].to_dict("records") == [{"date": GRID[label].as_of, "key": "AAA", "sic": "3826"} for label in LABELS]
    assert list(tables["spy_closes"]["date"]) == DAYS and list(tables["spy_closes"]["close"]) == list(got.spy_closes())
    assert got.lab_tables("sic_codes")["sic_codes"] is tables["sic_codes"]                       # each is made once
    config = got.config(got.months_in(), purpose="new_feature", tables=got.lab_tables("sic_codes"))
    assert list(config.panel.tables) == ["sic_codes"]                                            # only what was asked for


@pytest.mark.parametrize("asked", [(), ("volume",), ("sic_codes", "french")])
def test_a_table_the_lab_does_not_give_and_no_name_at_all_are_refused(tmp_path, asked):
    with pytest.raises(ValueError, match="sic_codes, spy_closes"):
        _with_the_labs_tables(tmp_path).lab_tables(*asked)


def test_settings_that_name_no_file_for_a_table_say_so(tmp_path):
    with pytest.raises(ValueError, match="name no"):
        _read(tmp_path).lab_tables("sic_codes")
    with pytest.raises(ValueError, match="name no"):
        _read(tmp_path).lab_tables("spy_closes")


def test_the_labs_own_tables_name_the_record_of_the_sic_codes(tmp_path, monkeypatch):
    from research.lab import feature_tables

    monkeypatch.setenv("RESEARCH_DATA_ROOT", str(tmp_path))

    assert run_settings.default_tables("sp400")["feature_tables_result"] == feature_tables.RESULT
    assert run_settings.default_tables("sp400")["filed_result"] == feature_tables.FILED_RESULT
    assert run_settings.default_tables("sp400")["filed_folder"] == tmp_path / "panels" / "phase2"


def test_the_settings_hand_the_filed_figures_by_name(tmp_path):
    """The three tables of 23 Dec 2026: two from the filed folder, and the market caps from the universe table."""
    from datetime import date as day

    got = _with_the_labs_tables(tmp_path)
    folder, record = tmp_path / "phase2", tmp_path / "filed_figures.json"
    folder.mkdir()
    rows = {"filed_figures": [{"date": day(2021, 11, 1), "filings": "1", "item": "assets", "tag": "Assets", "period_end": day(2021, 9, 30),
                               "kind": "balance", "value": 5.0}],
            "filed_for": [{"date": GRID[label].as_of, "key": "AAA", "filings": "1"} for label in LABELS]}
    named = {}
    for name, found in rows.items():
        path = folder / f"{name}_sp500.parquet"
        pd.DataFrame(found).to_parquet(path)
        named[name] = {"sp500": {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}}
    record.write_text(json.dumps(named), encoding="utf-8")
    with pytest.raises(ValueError, match="name no"):
        got.lab_tables("filed_figures")                                                          # settings that name no such folder
    got = dataclasses.replace(got, filed_folder=folder, filed_result=record)

    tables = got.lab_tables("filed_figures", "filed_for", "market_caps")

    assert {name: tables[name].to_dict("records") for name in rows} == rows
    assert list(tables["market_caps"].columns) == ["date", "key", "market_cap", "share_count_source", "share_count_age_days"]


def test_a_run_may_still_pass_spy_closes_and_factors_of_its_own(tmp_path):
    got = _with_everything(tmp_path)
    closes, factors, source = pd.Series([1.0], index=[DAYS[0]]), {DAYS[0]: {"Mkt-RF": 0.1}}, {"downloaded_utc": "2026-01-01T00:00:00+00:00"}

    config = got.config(got.months_in(), purpose="existing_score", spy_closes=closes, factor_days=factors, factor_source=source)

    assert config.spy_closes is closes and config.factor_days is factors and config.factor_source is source


def test_factors_passed_by_a_run_do_not_take_the_labs_download_date(tmp_path):
    """A run that hands its own factor table says where it came from itself: the lab's date is not put on it."""
    got = _with_everything(tmp_path)

    config = got.config(got.months_in(), purpose="existing_score", factor_days={DAYS[0]: {"Mkt-RF": 0.1}})

    assert config.factor_source is None                                            # the harness then refuses it: no download date


def test_settings_that_name_neither_hand_neither(tmp_path):
    config = _read(tmp_path).config(_read(tmp_path).months_in(), purpose="existing_score")

    assert config.spy_closes is None and config.factor_days is None and config.factor_source is None


def test_spy_named_and_not_pulled_is_an_error_when_a_config_is_made_not_a_report_with_a_blank(tmp_path):
    from research.lab import paths

    membership, universe = _tables(tmp_path)
    got = run_settings.read("sp500", membership=membership, universe=universe, trading_days=DAYS, files=None,
                            spy_file=tmp_path / "spy" / "all" / "SPY.json", spy_result=tmp_path / "pull_spy.json")

    assert got.months_in()                                                         # the settings themselves are made without it
    with pytest.raises(paths.DataMissingError):
        got.config(got.months_in(), purpose="new_feature")


def test_the_labs_own_settings_carry_spy_and_the_french_files(tmp_path, monkeypatch):
    from tests.research.test_lab_french import _folder

    membership, universe = _tables(tmp_path)
    spy_file, spy_result = _spy_files(tmp_path)
    french_folder, french_manifest = _folder(tmp_path)
    market = tmp_path / "SPY.jsonl"
    market.write_text("\n".join(json.dumps({"date": day.isoformat()}) for day in DAYS) + "\n", encoding="utf-8")
    monkeypatch.setattr(run_settings, "default_tables", lambda index: {
        "membership": membership, "universe": universe, "market_days": market, "spy_file": spy_file, "spy_result": spy_result,
        "french_folder": french_folder, "french_manifest": french_manifest})
    monkeypatch.setattr(prices, "default_files", lambda: object())
    monkeypatch.setattr(prices, "last_price_day", lambda given: DAYS[-1])
    monkeypatch.setattr(prices, "default_no_return_months", lambda: set())

    got = run_settings.for_index("sp500")

    config = got.config(got.months_in(), purpose="new_feature")
    assert config.spy_closes is not None and config.factor_days and config.factor_source["library"] == "the Kenneth French Data Library"
    assert config.controls == {}                                                   # these made-up tables name no control table
