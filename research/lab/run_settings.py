"""
A run's settings for either index (the owner, 12 Dec 2026: "build the module that
makes a run's settings for either index, tests first, before Phase 2; the
evaluate-factor skill uses it."; registry phase-1.yaml,
decisions_added_12_dec_2026_late_morning).

WHY. The harness takes a `Config` for ONE index: its months, its members,
the loader, the sectors and the market caps. Until 12 Dec 2026 that was put
together in two scripts of Phase 1 and in no module of the lab:
gate_checks.World (the S&P 500 only; the record of the gates as they ran)
and the run script of WS00-H2016 (both indexes; never called again). A
workstream session would have had to copy one. This module is what
gate_checks.World does for the S&P 500, for either index, so that every
workstream runs on the same months and members. Neither script is changed.

WHAT IT GIVES (`for_index(index)` -> `Settings`):
  days          the market's trading days, ended at the last complete month
                the price files cover (research.lab.calendar.covered)
  months        the index's months, oldest first (research.lab.calendar.Month)
  members       {month label: the member keys}, from the lab's monthly
                membership table
  sectors       {(month label, key): sector}, from the lab's universe table.
                A sector that is not known has NO entry: it is not "General"
  market_caps   {(month label, key): market cap}. A name with no market cap
                has NO entry: nothing is filled in
  no_return     the months ruled to have no return
  load_name     load_name(key) -> the name's stretches from the price door,
                each name read once. A name the door cannot load has no
                price series: its return is missing and counted, and the
                name is kept with the reason (`not_loaded`)
  load_price_only   the same from the split-adjusted closes, for the
                price-only figure beside the headline (the owner, 14 Dec 2026,
                1.2); its refused names are kept in `not_loaded_price_only`
  source        the lab's own source for a feature that reads prices or
                filings (research.lab.loader.Lab), with the lab's corrected
                company numbers; made once
  membership_table   the membership table's file name and SHA-256, which every
                report prints (the owner, 20 Dec 2026, 2c)
  lab_tables    the tables the lab gives a feature that asks for them, each
                held to its hash: SIC codes, SPY's closes, the filed figures
                with whose they are, and the market caps
                (research.lab.feature_tables; the owner, 23 Dec 2026)
  months_in     the months of the splits asked for. With nothing asked:
                discovery and validation. The lockbox only when asked by
                name; the harness and the returns door still refuse a new
                feature there
  config        a research.lab.harness.Config from all of it, for the months
                and the purpose given

WHAT IT REFUSES, loudly: an index the lab does not have; a membership table
of another index; a month the calendar has whose days are not the
calendar's (a month the calendar does not reach yet is kept as the table has
it, as gate_checks.World keeps it); a member month
with no row in the universe table (or a row with no member month); a month
handed to `config` that is not one of the index's.

Nothing here computes a return or a score, and nothing fetches.
"""
from __future__ import annotations

import hashlib
import io
import json
from dataclasses import dataclass, field, fields
from datetime import date
from pathlib import Path

import pandas as pd

from research.lab import calendar, harness, paths, prices, returns
from research.lab.features import interface

INDEXES = ("sp500", "sp400")
SPLITS = ("discovery", "validation", "lockbox")
SEARCHED = ("discovery", "validation")           # what a workstream may measure a new feature on (PROGRAM.md Section 6.3)
_TABLES = Path(__file__).resolve().parents[1] / "workstreams" / "phase-1"        # the lab's tables of rulings and members


def _the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def _known(index: str) -> None:
    if index not in INDEXES:
        raise ValueError(f"the lab has the indexes {' and '.join(INDEXES)}, not {index!r}")


@dataclass
class Settings:
    """What one index's runs are made from. Made by `read` or `for_index`."""
    index: str
    days: list
    months: list
    members: dict
    sectors: dict
    market_caps: dict
    no_return: frozenset
    files: object = None
    control_table: object = None                 # the control table's file (research.lab.controls), or None: no controls are handed
    control_result: object = None                # the result file that names that table by its hash
    spy_file: object = None                      # SPY's fully adjusted closes as the pull saved them (research.lab.spy), or None: none handed
    spy_result: object = None                    # the result that names that file by its hash and says the check on the series passed
    french_folder: object = None                 # the folder of the two Kenneth French files (research.lab.french), or None: none handed
    french_manifest: object = None               # the manifest that names those files by their hashes and download times
    profile_rule: object = None                  # the sector profile rule `scoring_source` was made with, once it is made
    not_loaded: dict = field(default_factory=dict)
    labs_own: bool = False                       # True only where `for_index` made them: the working copy's own tables (6.2)
    not_loaded_price_only: dict = field(default_factory=dict)
    _stretches: dict = field(default_factory=dict, repr=False)
    _price_only: dict = field(default_factory=dict, repr=False)
    _source: object = field(default=None, repr=False)
    _scoring_source: object = field(default=None, repr=False)
    _controls: object = field(default=None, repr=False)
    _spy: object = field(default=None, repr=False)
    _factors: object = field(default=None, repr=False)
    universe_file: object = None                 # the universe table's file: the SIC codes a feature may be handed (research.lab.feature_tables)
    feature_tables_result: object = None         # the record that names that file by its hash; None: no SIC codes are handed
    filed_folder: object = None                  # the folder of the two tables of filed figures, or None: none are handed
    filed_result: object = None                  # the record that names their files by their hashes (research.lab.feature_tables.FILED_RESULT)
    _lab_tables: dict = field(default_factory=dict, repr=False)
    membership_table: object = None              # {"file", "sha256"}: the membership table these were read from (2c)
    _made_as: object = field(default=None, init=False, repr=False)       # which object `for_index` made: a copy is another

    def is_the_labs_own(self) -> bool:
        """Whether this is the very object `for_index` made. A copy of it, deep or not, is not (the owner, 14 Dec 2026: "the
        lab's own object; a copy refused")."""
        return self.labs_own is True and self._made_as == id(self)

    def load_name(self, key: str) -> list:
        """A name's stretches for the returns door (fully adjusted closes), read once. A name the door cannot load has
        no price series: [] here, and the reason under `not_loaded`. A name with no price file (the door's [] answer)
        is kept there too, with the reason "no price file" (the owner, 14 Dec 2026, 4.6: "Every report lists the names the
        door refused, with the reasons; under "new_feature" any reason but "no price file" stops the run")."""
        if key not in self._stretches:
            try:
                self._stretches[key] = prices.stretches_for(key, self.files)
            except (ValueError, FileNotFoundError) as exc:
                self.not_loaded[key] = f"{type(exc).__name__}: {str(exc)[:140]}"
                self._stretches[key] = []
            else:
                if not self._stretches[key]:
                    self.not_loaded[key] = harness.NO_PRICE_FILE
        return self._stretches[key]

    def load_price_only(self, key: str) -> list:
        """A name's stretches of SPLIT-ADJUSTED closes, read once: the price-only figure beside the total-return
        headline (the owner, 14 Dec 2026, his ruling 1.2 on report 01a: "Every report gives a price-only headline beside
        the total-return one: a figure, no verdict"), read as the WS00-H2016 run read them. A name the door cannot
        load has [] here, and the reason under `not_loaded_price_only`, its own record beside `not_loaded`."""
        if key not in self._price_only:
            try:
                self._price_only[key] = prices.stretches_for(key, self.files, adjusted="split")
            except (ValueError, FileNotFoundError) as exc:
                self.not_loaded_price_only[key] = f"{type(exc).__name__}: {str(exc)[:140]}"
                self._price_only[key] = []
            else:
                if not self._price_only[key]:
                    self.not_loaded_price_only[key] = harness.NO_PRICE_FILE
        return self._price_only[key]

    def source(self):
        """THE LAB'S OWN SOURCE FOR FEATURES (research.lab.loader.Lab), made once: what a feature that reads prices or
        filings is handed a name through. Company numbers: SEC's current ticker file, with the lab's own tables of
        past members and of members new to it in 2016-2021 over it, the earlier companies, and the changes of number
        ruled "carried on" (as gate_checks.World.lab_source). A company with no facts file held gives None. No sector
        profile is handed over: the lab's sector is the universe table's (`sectors`)."""
        if self._source is None:
            self._source = self._lab_source(profile_of=lambda key, cik: None)
        return self._source

    def scoring_source(self):
        """THE LAB'S OWN SOURCE FOR SCORING THE EXISTING FACTORS, made once: `source`, with the sector profile the
        engine scores a name on (research.lab.profiles.lab_rule, the rule registered under WS00-H2016) and the symbol
        to show for a key. The control table is scored through it. The rule is kept as `profile_rule`: its `source`
        says which part of the rule gave each name its profile."""
        if self._scoring_source is None:
            from research.lab import profiles

            self.profile_rule = profiles.lab_rule()
            self._scoring_source = self._lab_source(profile_of=self.profile_rule, ticker_of=self.profile_rule.ticker_of)
        return self._scoring_source

    def _lab_source(self, **more):
        import csv

        from research.lab import company_numbers as numbers
        from research.lab import loader
        from research.lab0 import edgar_raw

        listing = json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8"))
        today = dict(edgar_raw.ticker_map(listing))
        for path in (_TABLES.parent / "ws-00" / "past_members.csv", _TABLES / "new_members.csv"):
            with open(path, encoding="utf-8", newline="") as handle:
                for row in csv.DictReader(handle):
                    if row["cik"]:
                        today[row["key"]] = row["cik"]

        def facts_of(cik: str) -> dict | None:
            for folder in ("edgar", "edgar_phase1"):
                path = paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz"
                if path.is_file():
                    return edgar_raw.read_json(path)
            return None

        return loader.Lab(self.files, today=today, earlier=numbers.read_earlier([_TABLES / "predecessors.csv", _TABLES / "earlier_numbers.csv"]),
                          carried=numbers.read_carried_on(_TABLES / "carried_on.csv"), facts_of=facts_of, **more)

    def controls(self) -> dict:
        """THE FOUR CONTROLS (the owner, 12 Dec 2026, session 3: "run_settings hands it to every run. The incremental row
        regresses out those four."): the existing score's four factors as features that read the lab's control table
        (research.lab.controls), read once and held to the hash its result file names. {} where the settings name no
        control table (settings read from made-up tables). A table that is named and not there is an error."""
        if self.control_table is None:
            return {}
        if self._controls is None:
            from research.lab import controls

            self._controls = controls.from_result(self.control_table, self.control_result, self.index)
        return self._controls

    def spy_closes(self):
        """SPY'S TOTAL-RETURN CLOSES by day, for the long-only figure over SPY (PROGRAM.md Section 6.2, item 4; the owner,
        12 Dec 2026, session 3: "Total return, as for members"): Alpaca's fully adjusted closes with the dividends ruled
        on 12 Dec 2026 (session 4) taken out, read once from the files the result names by their hashes, and only if
        that result says the check passed (research.lab.spy.from_result; the lab's own result is
        results/spy_series.json, never the pull's). None where the settings name no file. A file that is named and
        not there is an error."""
        if self.spy_file is None:
            return None
        if self._spy is None:
            from research.lab import spy

            self._spy = spy.from_result(self.spy_file, self.spy_result)
        return self._spy

    def factors(self):
        """THE KNOWN FACTORS (PROGRAM.md Section 6.2, item 10): the Kenneth French Data Library's two daily files, read
        once and held to the hashes the manifest names (research.lab.french.Table: `days` for the harness, `source`
        with the download date every report states). None where the settings name no folder."""
        if self.french_folder is None:
            return None
        if self._factors is None:
            from research.lab import french

            self._factors = french.read(self.french_folder, self.french_manifest)
        return self._factors

    def lab_table(self, name: str):
        """ONE OF THE TABLES THE LAB GIVES A FEATURE (research.lab.feature_tables.LabTable: the frame, and what a
        report says of it), made once and held to its hash (the owner, 23 Dec 2026, his ruling 7 on WS-06's places)."""
        from research.lab import feature_tables

        if name not in feature_tables.NAMES:
            raise ValueError(f"the lab gives a feature the tables {', '.join(feature_tables.NAMES)}, not {name!r}")
        if name not in self._lab_tables:
            as_of_days = {month.label: month.as_of for month in self.months}
            if name in (feature_tables.SIC_CODES, feature_tables.MARKET_CAPS):
                if self.universe_file is None or self.feature_tables_result is None:
                    raise ValueError(f"these settings name no file and record for {name}")
                read = feature_tables.sic_codes if name == feature_tables.SIC_CODES else feature_tables.market_caps
                made = read(self.universe_file, self.feature_tables_result, self.index, as_of_days)
            elif name in (feature_tables.FILED_FIGURES, feature_tables.FILED_FOR):
                if self.filed_folder is None or self.filed_result is None:
                    raise ValueError(f"these settings name no file and record for {name}")
                path = Path(self.filed_folder) / f"{name}_{self.index}.parquet"
                made = (feature_tables.filed_figures(path, self.filed_result, self.index) if name == feature_tables.FILED_FIGURES
                        else feature_tables.filed_for(path, self.filed_result, self.index, as_of_days))
            else:
                closes = self.spy_closes()
                if closes is None:
                    raise ValueError(f"these settings name no file for {name}")
                made = feature_tables.spy_closes(closes, self.spy_result)
            self._lab_tables[name] = made
        return self._lab_tables[name]

    def lab_tables(self, *names: str) -> dict:
        """{name: frame} of the tables asked for, for `config(..., tables=...)`: "sic_codes", "spy_closes", and the three a
        feature on company numbers asks for together, "filed_figures", "filed_for" and "market_caps". Ask for the
        ones the feature reads and no other: the report names each one it was handed, with its known limit."""
        from research.lab import feature_tables

        if not names:
            raise ValueError(f"name the tables the feature reads: {', '.join(feature_tables.NAMES)}")
        return {name: self.lab_table(name).frame for name in names}

    def months_in(self, *splits: str) -> list:
        """The index's months in the splits asked for, oldest first. With none asked: discovery and validation."""
        wanted = splits or SEARCHED
        unknown = [name for name in wanted if name not in SPLITS]
        if unknown:
            raise ValueError(f"a split is {', '.join(SPLITS)}, not {unknown[0]!r}")
        return [month for month in self.months if calendar.split_of_month(month.label) in wanted]

    def panel(self, months: list, *, source=None, tables: dict | None = None) -> interface.Panel:
        return interface.Panel(source, months, {month.label: self.members[month.label] for month in months}, universe=self.index, tables=tables)

    def config(self, months: list, *, purpose: str, horizons: tuple = returns.HORIZONS, controls: dict | None = None, noise_seed=None,
               tier_b: bool = False, run: dict | None = None, source=None, tables: dict | None = None, registry=None, spy_closes=None,
               factor_days=None, factor_source=None, registry_folder=None) -> harness.Config:
        """The harness's Config for these months of this index.

        purpose      research.lab.locks.PURPOSES: "new_feature" for anything a workstream tests
        horizons     holding periods in trading days; the first is the primary one
        controls     {name: Feature}: what the incremental IC is measured beyond. None (nothing asked): the lab's four
                     controls, the existing score's factors from the control table (`controls`), under every purpose.
                     UNDER "new_feature" PASS NONE: the harness refuses a run whose controls are not the control table
                     held to the hash its result names, any other controls and {} alike (the owner, 12 Dec 2026, session
                     4). Under the lead's purposes a run may pass controls of its own, or {} for none
        noise_seed   FOR THE LEAD'S PURPOSES ONLY (a run of the existing score): the seed of the run's noise bar; None:
                     no noise bar, and no verdict. Under "new_feature" pass none: the harness takes the seed from the
                     feature's registry entry and refuses one passed by hand (the owner, 12 Dec 2026)
        tier_b       FOR THE LEAD'S PURPOSES ONLY: True: the run asks for a Tier B verdict too (both bars at 0.5%).
                     Under "new_feature" pass none: Tier B's bar is made in every run
        spy_closes   SPY's total-return closes by day. None (nothing asked): the lab's own (`spy_closes`)
        factor_days, factor_source   the known factors by day, and what the report says of where they came from.
                     None (nothing asked): the lab's own files with their download date (`factors`). A run that
                     passes a factor table of its own passes its source too: the lab's date is not put on it
        source       hands a feature one name in one month (research.lab.loader); None for a feature that reads
                     only the panel's tables
        registry_folder   the registry files a new feature's entry is read from; None: the working copy's own

        UNDER "new_feature" THE CONFIG IS EXACTLY WHAT THIS MAKES (the owner, 14 Dec 2026, his ruling on 6.2, 4.3, 4.2, 1.3
        and 6.7 of report 01a): "the protocol's months (months_in()), the four holds, a step of 21, the default minimum
        of names, and the working copy's own registry folder, control result, SPY closes, factor table, sectors, market
        caps and loader. Anything else is refused, not stamped." So under that purpose `months` must be months_in(),
        and only `source` (the lab's own, settings.source(), or none) and `tables` may be passed; anything else passed
        is refused (harness.NotTheLabsSettings). The Config carries these settings (`settings`), and the harness checks
        them against it, and that `for_index` made them. AT THE RUN the harness reads the files again (`for_index`),
        refuses settings that differ (`differs`), and makes the run on the ones it read (the owner, 20 Dec 2026, 2c)."""
        mine = {month.label: month for month in self.months}
        strangers = [month.label for month in months if mine.get(month.label) != month]
        if strangers:
            raise ValueError(f"not a month of the {self.index}'s as the lab has it: {strangers[0]}")
        if purpose == harness.NEW_FEATURE:
            by_hand = [name for name, given in (("controls", controls), ("noise_seed", noise_seed), ("run", run), ("registry", registry),
                                                ("spy_closes", spy_closes), ("factor_days", factor_days), ("factor_source", factor_source),
                                                ("registry_folder", registry_folder)) if given is not None]
            if tier_b is not False:
                by_hand.append("tier_b")
            if tuple(horizons) != tuple(returns.HORIZONS):
                by_hand.append(f"horizons (the four are {', '.join(map(str, returns.HORIZONS))}, in that order)")
            if source is not None and source is not self._source:
                by_hand.append("source (the lab's own, settings.source(), or none)")
            if list(months) != self.months_in():
                by_hand.append("months (the protocol's are months_in(): every discovery and validation month)")
            if by_hand:
                raise harness.NotTheLabsSettings(
                    f"under {harness.NEW_FEATURE!r} a run's Config is exactly what run_settings makes (the owner, 14 Dec 2026, 6.2): "
                    f"{'; '.join(by_hand)} passed by hand. Make it with settings.config(settings.months_in(), purpose="
                    f"{harness.NEW_FEATURE!r}), with source=settings.source() for a feature that reads names. Nothing is made.")
        if spy_closes is None:
            spy_closes = self.spy_closes()
        if factor_days is None and factor_source is None and self.factors() is not None:
            factor_days, factor_source = self.factors().days, self.factors().source
        return harness.Config(panel=self.panel(months, source=source, tables=tables), months=months, trading_days=self.days, purpose=purpose,
                              load_name=self.load_name, horizons=horizons, sectors=self.sectors, market_caps=self.market_caps,
                              spy_closes=spy_closes, factor_days=factor_days, factor_source=factor_source,
                              controls=self.controls() if controls is None else controls, control_result=self.control_result,
                              no_return=self.no_return, registry=registry, run=run, noise_seed=noise_seed, tier_b=tier_b,
                              registry_folder=registry_folder, settings=self, refused_names=self.not_loaded,
                              load_price_only=self.load_price_only)


def read(index: str, *, membership, universe, trading_days: list, files, no_return=frozenset(), control_table=None,
         control_result=None, spy_file=None, spy_result=None, french_folder=None, french_manifest=None,
         feature_tables_result=None, filed_folder=None, filed_result=None) -> Settings:
    """One index's settings from its two tables and the market's days.

    membership     the lab's monthly membership table: month, as_of, entry, universe, key
    universe       the lab's universe table: month, ticker (the lab's key), sector, market_cap
    trading_days   the market's own trading days, already ended where the price files end
    files          research.lab.prices.Files, for the price door
    no_return      {(key, universe, month)} ruled to have no return
    control_table, control_result   the control table and the result file that names it by its hash
                   (research.lab.controls); None: these settings hand a run no controls. Neither is read here: a
                   Config reads them, so the script that MAKES the table can use these settings
    spy_file, spy_result   SPY's fully adjusted closes and the pull's result that names the file (research.lab.spy);
                   None: no closes of SPY are handed
    french_folder, french_manifest   the two Kenneth French files and their manifest (research.lab.french); None:
                   no factors are handed
    feature_tables_result   the record that names the universe table by its hash, for the SIC codes a feature may be
                   handed (research.lab.feature_tables); None: none are. Not read here: `lab_table` reads it
    filed_folder, filed_result   the folder of the filed figures' two tables and the record that names them by their
                   hashes; None: none are handed. Not read here either"""
    _known(index)
    body = Path(membership).read_bytes()         # read once: the digest is of the bytes the members come from
    table = pd.read_parquet(io.BytesIO(body))
    others = sorted(set(table["universe"]) - {index})
    if others:
        raise ValueError(f"the membership table holds rows of {', '.join(others)}; the {index}'s was asked for")
    found: dict[str, calendar.Month] = {}
    for label, as_of, entry in sorted({(row.month, _the_day(row.as_of), _the_day(row.entry)) for row in table.itertuples()}):
        month = calendar.Month(label, as_of, entry)
        if found.setdefault(label, month) != month:
            raise ValueError(f"the membership table gives the month {label} two pairs of days")
    grid = {month.label: month for month in calendar.month_grid(trading_days)}
    # A month the calendar has is held to the calendar's days. A month the calendar does not reach yet (the table's last
    # month, entered after the price files end) is kept as the table has it, as gate_checks.World keeps it: the harness
    # drops a month whose hold is not finished, with the reason.
    wrong = [label for label, month in found.items() if label in grid and grid[label] != month]
    if wrong:
        raise ValueError(f"the membership table's months are not the calendar's: {wrong[:5]}")
    members = {label: sorted(rows["key"]) for label, rows in table.groupby("month", sort=True)}

    facts = pd.read_parquet(universe, columns=["month", "ticker", "sector", "market_cap"])
    member_months = set(zip(table["month"], table["key"]))
    fact_months = set(zip(facts["month"], facts["ticker"]))
    if member_months != fact_months:
        raise ValueError(f"the universe table and the membership table of the {index} do not hold the same names: "
                         f"{len(member_months - fact_months)} member month(s) with no row of the universe table, "
                         f"{len(fact_months - member_months)} row(s) of it with no member month")
    sectors = {(row.month, row.ticker): row.sector for row in facts.itertuples() if isinstance(row.sector, str)}
    market_caps = {(row.month, row.ticker): float(row.market_cap) for row in facts.itertuples() if row.market_cap == row.market_cap}
    return Settings(index=index, days=list(trading_days), months=[found[label] for label in sorted(found)], members=members, sectors=sectors,
                    market_caps=market_caps, no_return=frozenset(no_return), files=files, control_table=control_table,
                    control_result=control_result, spy_file=spy_file, spy_result=spy_result, french_folder=french_folder,
                    french_manifest=french_manifest, universe_file=universe, feature_tables_result=feature_tables_result,
                    filed_folder=filed_folder, filed_result=filed_result,
                    membership_table={"file": Path(membership).name, "sha256": hashlib.sha256(body).hexdigest()})


# What two Settings are compared by: everything `read` puts in them.
_READ_FROM_THE_FILES = ("index", "days", "months", "members", "sectors", "market_caps", "no_return", "files", "control_table", "control_result",
                        "spy_file", "spy_result", "french_folder", "french_manifest", "universe_file", "feature_tables_result", "filed_folder",
                        "filed_result", "membership_table")


def _same(one, other) -> bool:
    """Whether two values are equal, the series and frames inside lists and dicts too."""
    if one is other:
        return True
    if isinstance(one, (pd.Series, pd.DataFrame)) or isinstance(other, (pd.Series, pd.DataFrame)):
        return type(one) is type(other) and one.equals(other)
    if isinstance(one, dict) and isinstance(other, dict):
        return one.keys() == other.keys() and all(_same(one[key], other[key]) for key in one)
    if isinstance(one, (list, tuple)) and isinstance(other, (list, tuple)):
        return len(one) == len(other) and all(_same(a, b) for a, b in zip(one, other))
    return bool(one == other)


def differs(given: Settings, fresh: Settings) -> list[str]:
    """[what of `given` is not what `fresh` holds, each "name (what it should be)"]; [] where nothing is. `fresh` is
    settings just read from the files (the owner, 20 Dec 2026, his ruling 2c on report 01c: "the harness builds the lab's
    settings from the files itself at the run and refuses a Config that differs").

    Compared by value: everything `read` puts in a Settings; a method replaced on the object; and what `given` has read
    since and keeps (the names' stretches, the names the door refused, SPY's closes, the controls' table, the factors,
    the source for features). A name `given` has loaded is loaded into `fresh` for it. WHAT CANNOT BE COMPARED (what a source has read, a
    control's own function) is not used either: the harness makes the run from `fresh`."""
    from research.lab import loader

    wrong = [f"{name} (replaced by hand on the settings)" for name in sorted(set(vars(given)) - {part.name for part in fields(Settings)})]
    wrong += [f"{name} (not what the lab's files give)" for name in _READ_FROM_THE_FILES if not _same(getattr(given, name), getattr(fresh, name))]
    for name, load, refused in (("_stretches", fresh.load_name, "not_loaded"), ("_price_only", fresh.load_price_only, "not_loaded_price_only")):
        held, reasons = getattr(given, name), getattr(given, refused)
        odd = [key for key in sorted(held) if not _same(held[key], load(key))]
        if odd:
            wrong.append(f"{name} (closes that are not the price door's: {', '.join(odd[:5])}{'' if len(odd) <= 5 else f' and {len(odd) - 5} more'})")
        should = {key: reason for key, reason in getattr(fresh, refused).items() if key in held}
        if type(reasons) is not dict or reasons != should:
            wrong.append(f"{refused} (not the price door's own record of the names it refused)")
    if not _same(given._spy, None) and not _same(given._spy, fresh.spy_closes()):
        wrong.append("spy_closes (not the closes in the lab's file)")
    if given._controls is not None and given._controls is not fresh.controls():
        hashes = [getattr(made, "sha256", None) for made in (given._controls, fresh.controls())]
        if None in hashes or hashes[0] != hashes[1] or list(given._controls) != list(fresh.controls()):
            wrong.append("controls (not the lab's control table)")
    if given._factors is not None:
        ours = fresh.factors()
        if ours is None or not (_same(given._factors.days, ours.days) and _same(given._factors.source, ours.source)):
            wrong.append("factors (not the lab's factor files)")
    if given._source is not None:
        parts = ("files", "today", "earlier", "carried")
        if type(given._source) is not loader.Lab or not all(_same(getattr(given._source, part), getattr(fresh.source(), part)) for part in parts):
            wrong.append("source (the lab's own, settings.source(), or none)")
    return wrong


def default_tables(index: str) -> dict:
    """Where the lab keeps what `for_index` reads: the index's two tables, the file the market's trading days are
    read from (its dates only; no price of it is read), the control table with the result file that names it, SPY's
    fully adjusted closes with the pull's result, and the two Kenneth French files with their manifest."""
    from research.lab import controls, feature_tables, french, spy

    _known(index)
    return {"membership": paths.panels("phase1", f"membership_monthly_{index}.parquet"),
            "universe": paths.panels("phase1", f"universe_{index}.parquet"),
            "market_days": paths.raw("yfinance", "SPY", "SPY.jsonl"),
            "control_table": controls.table_path(), "control_result": controls.RESULT,
            "spy_file": spy.file("all"), "spy_result": spy.SERIES_RESULT,       # the check on the series as handed over, not the pull's own
            "french_folder": french.folder(), "french_manifest": french.MANIFEST,
            "feature_tables_result": feature_tables.RESULT,
            "filed_folder": paths.panels("phase2"), "filed_result": feature_tables.FILED_RESULT}


def for_index(index: str) -> Settings:
    """The lab's own settings for one index: its tables, the lab's price files, the calendar ended at the last
    complete month those files cover, and the months ruled to have no return. The only settings marked `labs_own`,
    which a new feature's run must be made from (the owner, 14 Dec 2026, 6.2)."""
    tables = default_tables(index)
    files = prices.default_files()
    lines = Path(paths.must_exist(tables["market_days"])).read_text(encoding="utf-8").splitlines()
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in lines if line.strip())
    days = calendar.covered(all_days, last_price_day=prices.last_price_day(files))
    settings = read(index, membership=paths.must_exist(tables["membership"]), universe=paths.must_exist(tables["universe"]), trading_days=days,
                    files=files, no_return=frozenset(prices.default_no_return_months()), control_table=tables.get("control_table"),
                    control_result=tables.get("control_result"), spy_file=tables.get("spy_file"), spy_result=tables.get("spy_result"),
                    french_folder=tables.get("french_folder"), french_manifest=tables.get("french_manifest"),
                    feature_tables_result=tables.get("feature_tables_result"),
                    filed_folder=tables.get("filed_folder"), filed_result=tables.get("filed_result"))
    settings.labs_own, settings._made_as = True, id(settings)
    return settings
