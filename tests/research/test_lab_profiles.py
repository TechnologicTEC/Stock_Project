"""The sector profile the engine scores a name on (research.lab.profiles): the rule registered under WS00-H2016
(sector_source_confirmed), moved into the lab on 12 Dec 2026 so that the control table is scored with it. The
platform's profile where one is saved; for a past member, the Finnhub industry held for it where the company name
agrees; else Phase 0's fallback by SEC industry code; a name with none of these has no profile and is not scored.

Made-up names. Phase 0's own functions (research.lab0.sectors, research.lab0.identity) and the engine's classifier
are called as they are: nothing of them is stood in for."""
import json

from engine import screener
from research.lab import profiles


def _row(ticker: str, name: str, sector: str | None) -> dict:
    return {"cache_key": f"profile:{ticker}", "value_json": json.dumps({"ticker": ticker, "name": name, "sector": sector})}


PROFILE_ROWS = [_row("SOFT", "Softco Inc", "Software"), _row("BANK", "Bankco Inc", "Banking"), _row("ELEC", "Electro Utilities", "Utilities"),
                _row("OLDP", "Old Platform Co", "Software")]
LIVE = {"SOFT": "0000000001", "BANK": "0000000002", "ELEC": "0000000003"}
FILINGS = {"0000000001": {"sic": "7372", "sicDescription": "Prepackaged software", "name": "SOFTCO INC"},
           "0000000002": {"sic": "6021", "sicDescription": "National commercial banks", "name": "BANKCO INC"},
           "0000000003": {"sic": "4911", "sicDescription": "Electric services", "name": "ELECTRO UTILITIES"},
           "0000000010": {"sic": "7372", "sicDescription": "Prepackaged software", "name": "GONE SOFTWARE CORP"},
           "0000000011": {"sic": "6022", "sicDescription": "State commercial banks", "name": "FIRST GONE BANCORP"},
           "0000000012": {"sic": "", "name": "NO CODE HOLDINGS"},
           "0000000020": {"sic": "4911", "sicDescription": "Electric services", "name": "NEWLY FOUND POWER CO"}}
PAST = {"GONE@2018-01-02": {"key": "GONE@2018-01-02", "ticker": "GONE", "cik": "0000000010", "sec_title": "GONE SOFTWARE CORP", "log_name": "Gone Software"},
        "FGB@2019-05-01": {"key": "FGB@2019-05-01", "ticker": "FGB", "cik": "0000000011", "sec_title": "FIRST GONE BANCORP", "log_name": "First Gone Bancorp"},
        "NOCO@2017-03-01": {"key": "NOCO@2017-03-01", "ticker": "NOCO", "cik": "0000000012", "sec_title": "NO CODE HOLDINGS", "log_name": "No Code"}}
NEW = {"NFP": {"key": "NFP", "ticker": "NFP", "cik": "0000000020", "sec_name": "NEWLY FOUND POWER CO", "log_name": "Newly Found Power"},
       "NOCIK": {"key": "NOCIK", "ticker": "NOCIK", "cik": "", "sec_name": "", "log_name": "No Number"}}
HELD = {"GONE@2018-01-02": {"sector": "Banking", "name": "Gone Software Corp"},         # the name agrees: Finnhub's industry is used
        "FGB@2019-05-01": {"sector": "Software", "name": "Another Company Ltd"}}        # the name does not agree: the fallback


def _rule(**changes) -> profiles.Rule:
    given = dict(past=PAST, new=NEW, todays=["SOFT", "BANK", "ELEC"], live=LIVE, profile_rows=PROFILE_ROWS,
                 filing_index=lambda cik: FILINGS.get(cik, {}), finnhub_held=lambda key: HELD.get(key, {}))
    given.update(changes)
    return profiles.Rule(**given)


def test_a_name_of_todays_list_gets_the_platforms_profile():
    rule = _rule()

    assert rule("SOFT", "0000000001") == (screener.classify_sector_bucket("Software"), "Software", "Softco Inc")
    assert rule.source["SOFT"] == profiles.PLATFORM == "the platform's profile"


def test_a_name_that_is_not_on_todays_list_but_has_a_saved_profile_gets_it():
    rule = _rule()

    assert rule("OLDP", None) == (screener.classify_sector_bucket("Software"), "Software", "Old Platform Co")
    assert rule.source["OLDP"] == profiles.PLATFORM


def test_a_past_member_gets_the_finnhub_industry_held_for_it_where_the_company_name_agrees():
    rule = _rule()

    assert rule("GONE@2018-01-02", "0000000010") == (screener.classify_sector_bucket("Banking"), "Banking", "Gone Software Corp")
    assert rule.source["GONE@2018-01-02"] == profiles.FINNHUB_HELD == "the Finnhub industry held for a past member"


def test_a_past_member_whose_held_name_does_not_agree_gets_the_fallback_by_sec_industry_code():
    rule = _rule()

    got = rule("FGB@2019-05-01", "0000000011")

    # 6022 matches no known code on 4 digits and matches 6021 (Bankco) on 3: the bucket of today's names with that code
    assert got == (screener.classify_sector_bucket("Banking"), "State commercial banks", "FIRST GONE BANCORP")
    assert rule.source["FGB@2019-05-01"] == profiles.FALLBACK == "Phase 0's fallback by SEC industry code"


def test_a_name_with_no_industry_code_goes_to_the_engines_general_bucket_by_the_fallback():
    rule = _rule()

    assert rule("NOCO@2017-03-01", "0000000012") == (screener.DEFAULT_SECTOR_BUCKET, None, "NO CODE HOLDINGS")
    assert rule.source["NOCO@2017-03-01"] == profiles.FALLBACK


def test_a_member_new_to_the_lab_with_a_company_number_gets_the_fallback():
    rule = _rule()

    assert rule("NFP", "0000000020") == (screener.classify_sector_bucket("Utilities"), "Electric services", "NEWLY FOUND POWER CO")
    assert rule.source["NFP"] == profiles.FALLBACK


def test_a_name_with_none_of_them_has_no_profile_and_the_rule_says_so():
    rule = _rule()

    assert rule("NOCIK", None) is None and rule("STRANGER", None) is None
    assert rule.source["NOCIK"] == rule.source["STRANGER"] == profiles.NONE == "none: the name is not scored"


def test_a_name_is_looked_up_once():
    asked = []
    rule = _rule(finnhub_held=lambda key: asked.append(key) or HELD.get(key, {}))

    assert rule("GONE@2018-01-02", None) == rule("GONE@2018-01-02", None)
    assert asked == ["GONE@2018-01-02"]


def test_the_labs_own_rule_is_made_from_the_labs_files(tmp_path, monkeypatch):
    """`lab_rule`: the platform's profiles as Phase 0 saved them, SEC's current ticker file, the filing indexes of both
    pulls, the Finnhub files held for past members, the lab's two tables of members and the lab's own copy of the two
    stock lists. The site's lists cannot be read here by any door of the engine's, and the rule is made without them."""
    import gzip

    from engine import universe
    from research.lab import stock_lists

    def the_sites(*_, **__):
        raise AssertionError("the lab read the site's lists")

    raw = tmp_path / "raw"
    (raw / "prod_snapshot" / profiles.SNAPSHOT).mkdir(parents=True)
    (raw / "prod_snapshot" / profiles.SNAPSHOT / "api_cache.profile.jsonl").write_text(
        "\n".join(json.dumps(row) for row in PROFILE_ROWS) + "\n", encoding="utf-8")
    (raw / "edgar").mkdir()
    (raw / "edgar" / "company_tickers.json").write_text(json.dumps(
        {str(i): {"ticker": ticker, "cik_str": int(cik), "title": ticker} for i, (ticker, cik) in enumerate(LIVE.items())}), encoding="utf-8")
    (raw / "edgar" / "submissions").mkdir()
    (raw / "edgar_phase1" / "submissions").mkdir(parents=True)
    for cik, folder in (("0000000001", "edgar"), ("0000000002", "edgar"), ("0000000003", "edgar_phase1"), ("0001158449", "edgar_phase1")):
        entry = FILINGS.get(cik, {"sic": "7372", "sicDescription": "Prepackaged software", "name": "ADVANCE AUTO PARTS INC"})
        with gzip.open(raw / folder / "submissions" / f"CIK{cik}.submissions.json.gz", "wt", encoding="utf-8") as handle:
            json.dump(entry, handle)
    (raw / "finnhub" / "past_members").mkdir(parents=True)
    (raw / "finnhub" / "past_members" / "AAP.json").write_text(json.dumps({"sector": "Banking", "name": "Advance Auto Parts Inc"}), encoding="utf-8")
    monkeypatch.setenv("RESEARCH_DATA_ROOT", str(tmp_path))
    for door in ("tickers", "constituents", "_tickers", "_constituents", "_file"):
        monkeypatch.setattr(universe, door, the_sites)
    monkeypatch.setattr(stock_lists, "tickers", lambda index: ("SOFT", "BANK") if index == "sp500" else ("ELEC",))

    rule = profiles.lab_rule()

    assert rule("SOFT", None)[1] == "Software" and rule("ELEC", None)[1] == "Utilities"          # today's two lists, the saved profiles
    assert rule("AAP", "0001158449") == (screener.classify_sector_bucket("Banking"), "Banking", "Advance Auto Parts Inc")   # a real past member's row
    assert rule.source["AAP"] == profiles.FINNHUB_HELD
    assert rule.ticker_of("AAP") == "AAP" and rule.ticker_of("SOFT") == "SOFT"
    assert rule("ADT", "0001546640") is not None and rule.source["ADT"] == profiles.FALLBACK      # a member new to the lab: no file held, the fallback
