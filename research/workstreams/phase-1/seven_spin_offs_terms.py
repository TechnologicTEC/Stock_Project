"""The terms of the 7 spin-offs of 2021-26 that were read further on 11 Dec
2026, and of GE's day of 25 February 2019: each event's RATE and SYMBOL, each
sentence held against its saved document character for character, written
as two terms tables. (the owner, 12 Dec 2026: "The nine Alpaca calls: go. Dry runs
with their counts first."; the hand-over of 11 Dec: "a terms table for the
seven, each sentence checked against its saved document as big_steps_terms.py
does".) Written and committed before it is run. No call, no price, no
return, no score.

WHERE THE SENTENCES COME FROM. The lead's reading of 11 Dec 2026
(research/CHANGELOG.md, "THE 7, READ FURTHER" and "MAC AND GE"), each
sentence copied on 12 Dec from its saved document as
research.lab.annual_reports.as_text reads it. They are written below, in
EVENTS. This script trusts none of it:
  - each quoted sentence must be IN the saved document it names
    (raw/edgar_phase1/filings_read), compared with all white space taken out
    of both and nothing else changed (big_steps_terms.in_the_document). A
    sentence that is not there is NOT CITED.
  - a rate written as a decimal must be in its own sentence as written; a
    rate in words ("for every two and a half shares") was read by the lead
    against its fraction, and is marked so.
  - TWO RATES ARE MULTIPLIED only for FLEX and BDX (the owner, 11 Dec 2026: "two
    cited rates may be multiplied where the filing describes them as two
    steps of one distribution; record the arithmetic"). A third sentence,
    the one that describes the two steps as one distribution, must be in a
    saved document too. The product is written with its two factors.
  - the symbol must be a word of its own sentence.
  - THE COMPANY'S SEC NUMBER is not taken on trust: it must be the number
    SEC's dated ticker lists carry under the symbol on the first copy dated
    on or after the day, and the name on that list must share a distinctive
    word with the name the filing gives (research.lab0.identity
    .names_agree). Else the event is NOT put into a table.

GE's DAY, 25 FEBRUARY 2019, IS DIFFERENT IN TWO WAYS, said plainly.
  - ITS RATE IS WRITTEN "approximately 0.005403" in GE's own report, from
    the share counts of 31 December 2018, as DXC's was for HPE (taken on 8
    Dec). No saved document gives a final figure. Marked approximate.
  - NO SAVED SENTENCE GIVES WABTEC'S SYMBOL. GE's two reports name the
    company ("Westinghouse Air Brake Technologies Corporation ("Wabtec")")
    and never its ticker. The symbol asked is the lab's own member key WAB:
    the lab's universe table carries it under the number 0000943452 in
    February 2019, and SEC's first dated list (3 January 2021, the earliest
    there is) carries WAB under that number with a name that agrees with
    the filing's. THE LEAD'S READING, for the owner to overrule: that is a source
    and not a guess, and the two answers Alpaca gives as of two days must
    be one series besides (his rule of 8 Dec for a day before 2021).

THE TABLES, written only for events that have everything:
  spin_off_terms_seven_new.csv      a new listing (LYLT, CEG, VLTO): the
                                    columns of spin_off_terms_big_steps.csv
  spin_off_terms_seven_trading.csv  a company that already trades (WAB,
                                    BRBR, WBD, NXT, WAT): its close on the
                                    day times the cited shares a parent
                                    share (the owner, 8 Dec 2026)
Every other event is listed in the result with what it lacks. Nothing is
guessed and nothing is filled in. A table is never written over.

NOTHING IS APPLIED TO ANY SERIES. The closes are two other scripts'
(seven_first_closes.py and seven_closes_on_the_day.py), after the dry runs.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/seven_spin_offs_terms.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import big_steps_terms as checked  # noqa: E402  (starts on the scratch database; its main() is not run)

import csv  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import guard, identity  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "seven_spin_offs_terms.json"
TABLE_NEW = HERE / "spin_off_terms_seven_new.csv"
TABLE_TRADES = HERE / "spin_off_terms_seven_trading.csv"
NEW, TRADES = "a new listing", "a company that already trades"
COLUMNS_NEW = checked.COLUMNS
COLUMNS_TRADES = ("key", "day", "company", "symbol", "rate", "rate_is_approximate", "rate_accession", "says_rate", "second_rate",
                  "second_rate_accession", "says_second_rate", "says_one_distribution", "symbol_accession", "says_symbol", "symbol_source",
                  "cik", "name_on_secs_list")
TWO_STEPS_ALLOWED = ("FLEX", "BDX")            # the owner, 11 Dec 2026, by name
THE_LABS_OWN_KEY = "the lab's own member key"


def says(filer: str, accession: str, document: str, sentence: str) -> dict:
    return {"filer": filer, "accession": accession, "document": document, "says": sentence}


# Each sentence is a run of words copied from its saved document. "rate" is new shares for ONE parent share.
EVENTS = (
    {"key": "BFH", "day": "2021-11-08", "kind": NEW, "company": "Loyalty Ventures Inc.", "symbol": "LYLT", "cik": "0001870997",
     "rates": [{"rate": "2/5", "in_words": True, **says(
         "0001101215", "0001101215-21-000188", "form_8-k.htm",
         "ADS stockholders of record received one share of Loyalty Ventures common stock for every two and a half shares of ADS common stock.")}],
     "symbol_says": says("0001870997", "0001870997-21-000009", "form_8-k.htm",
                         "Following the Distribution, Loyalty Ventures became an independent, publicly-traded company with its common stock "
                         "listed under the symbol “LYLT” on the Nasdaq Global Select Market")},
    {"key": "EXC", "day": "2022-02-02", "kind": NEW, "company": "Constellation Energy Corporation", "symbol": "CEG", "cik": "0001868275",
     "rates": [{"rate": "1/3", "in_words": True, **says(
         "0001109357", "0001104659-22-010604", "tm224978d1_8k.htm",
         "Each Exelon shareholder received one share of Constellation’s common stock for every three shares of Exelon common stock held "
         "by such shareholder")}],
     "symbol_says": says("0001868275", "0001104659-22-010603", "tm224960d4_8k.htm",
                         "CONSTELLATION ENERGY CORPORATION Common Stock, without par value CEG The Nasdaq Stock Market LLC")},
    {"key": "DHR", "day": "2023-10-02", "kind": NEW, "company": "Veralto Corporation", "symbol": "VLTO", "cik": "0001967680",
     "rates": [{"rate": "1/3", "in_words": True, **says(
         "0001967680", "0001967680-23-000005", "vlto-20230927.htm",
         "who received one share of Veralto common stock for every three shares of Danaher common stock held as of the Record Date.")}],
     "symbol_says": says("0001967680", "0001967680-23-000005", "vlto-20230927.htm",
                         "Veralto is now a separate public company trading under the symbol “VLTO” on the New York Stock Exchange.")},
    {"key": "GE", "day": "2019-02-25", "kind": TRADES, "company": "Westinghouse Air Brake Technologies Corporation", "symbol": "WAB",
     "cik": "0000943452", "approximate": True,
     "rates": [{"rate": "0.005403", "in_words": False, **says(
         "0000040545", "0000950103-19-001836", "dp102173_8k.htm",
         "GE stockholders would receive approximately 0.005403 of a share of Wabtec common stock for each share of GE common stock held as "
         "of the record date for the Distribution")}],
     "the_day_says": says("0000040545", "0001206774-19-000569", "ge3551581-8k.htm",
                          "On February 25, 2019, General Electric Company (“GE”) completed the previously announced spin-off of its "
                          "transportation business and the subsequent merger of that business with a subsidiary of Westinghouse Air Brake "
                          "Technologies Corporation (“Wabtec”)"),
     "symbol_says": None},
    {"key": "POST", "day": "2022-03-11", "kind": TRADES, "company": "BellRing Brands, Inc.", "symbol": "BRBR", "cik": "0001772016",
     "rates": [{"rate": "1.267788", "in_words": False, **says(
         "0001772016", "0001193125-22-072132", "d319129d8k12b.htm",
         "each Post holder of record received 1.267788 shares of New BellRing Common Stock for each outstanding share of Post common stock "
         "owned by such holder as of the distribution record date.")}],
     "symbol_says": says("0001772016", "0001193125-22-072132", "d319129d8k12b.htm",
                         "New BellRing Common Stock has traded on the New York Stock Exchange on an uninterrupted basis under the ticker "
                         "symbol “BRBR.”")},
    {"key": "T", "day": "2022-04-11", "kind": TRADES, "company": "Warner Bros. Discovery, Inc.", "symbol": "WBD", "cik": "0001437107",
     "rates": [{"rate": "0.241917", "in_words": False, **says(
         "0000732717", "0000732717-22-000037", "t-20220421.htm",
         "Each AT&T shareholder was entitled to receive 0.241917 shares of WBD common stock for each share of AT&T common stock held as of "
         "the record date.")}],
     "symbol_says": says("0001437107", "0001193125-22-103051", "d328161d8k.htm",
                         "On April 11, 2022, WBD common stock commenced trading on Nasdaq under the ticker symbol “WBD”.")},
    {"key": "FLEX", "day": "2024-01-03", "kind": TRADES, "company": "Nextracker Inc.", "symbol": "NXT", "cik": "0001852131",
     "rates": [{"rate": "1", "in_words": True, **says(
                   "0001852131", "0000950103-24-000003", "dp204261_8k.htm",
                   "each holder of Flex Ordinary Shares held one share of Yuma Common Stock for each Flex Ordinary Share held by such holder "
                   "as of the record date.")},
               {"rate": "0.174185", "in_words": False, **says(
                   "0000866374", "0000866374-24-000005", "flex-20240102.htm",
                   "each share of Yuma Common Stock issued and outstanding as of immediately prior to the closing of the Merger automatically "
                   "converted into the right to receive a number of shares of Class A common stock, par value $0.0001, of Nextracker "
                   "(“Nextracker Class A Common Stock”) based on an exchange ratio of 0.174185")}],
     "one_distribution_says": says("0001852131", "0000950103-24-000003", "dp204261_8k.htm",
                                   "Flex closed the spin-off of all of its remaining interests in Nextracker to Flex shareholders"),
     "symbol_says": says("0001852131", "0000950103-24-000003", "dp204261_8k.htm",
                         "Class A Common Stock, par value $0.0001 NXT The Nasdaq Stock Market LLC")},
    {"key": "BDX", "day": "2026-02-10", "kind": TRADES, "company": "Waters Corporation", "symbol": "WAT", "cik": "0001000697",
     "rates": [{"rate": "1", "in_words": True, **says(
                   "0000010795", "0001193125-26-042827", "d104936d8k.htm",
                   "the Company distributed, on a pro rata basis (the “Distribution”), one share of SpinCo common stock, par value $0.01 per "
                   "share (“SpinCo Common Stock”), to each holder of Company common stock")},
               {"rate": "0.135343148384084", "in_words": False, **says(
                   "0000010795", "0001193125-26-042827", "d104936d8k.htm",
                   "was converted into the right to receive 0.135343148384084 shares of common stock, $0.01 par value per share, of Waters")}],
     "one_distribution_says": says("0000010795", "0001193125-26-042827", "d104936d8k.htm",
                                   "(3) following the Distribution, Merger Sub merged with and into SpinCo, with SpinCo as the surviving entity "
                                   "(the “Merger” and, together with the Separation and the Distribution, the “Transactions”)"),
     "symbol_says": says("0001000697", "0001193125-26-042819", "d23927d8k.htm",
                         "Common stock, par value $0.01 per share WAT New York Stock Exchange, Inc.")},
)
EXPECTED_DAYS = {("BFH", "2021-11-08"), ("EXC", "2022-02-02"), ("DHR", "2023-10-02"), ("POST", "2022-03-11"), ("T", "2022-04-11"),
                 ("FLEX", "2024-01-03"), ("BDX", "2026-02-10"), ("GE", "2019-02-25")}


def there(one: dict | None) -> bool | None:
    """Whether a sentence is in the saved document it names; None where there is no sentence or no saved document."""
    if one is None:
        return None
    return checked.in_the_document(one["filer"], one["accession"], one["document"], one["says"])


def ratio(text: str) -> float:
    top, _, bottom = text.partition("/")
    return float(top) / float(bottom) if bottom else float(top)


def product_text(rates: list[dict]) -> str:
    """The rate a parent share as text: the one rate as written, or for two steps the decimal one (the other being 1)."""
    if len(rates) == 1:
        return rates[0]["rate"]
    ones = [one for one in rates if ratio(one["rate"]) == 1.0]
    rest = [one for one in rates if ratio(one["rate"]) != 1.0]
    if len(rates) != 2 or len(ones) != 1 or len(rest) != 1:
        raise ValueError("two steps are multiplied only where one of them is one share for one share; anything else is written out by hand")
    return rest[0]["rate"]


def in_the_labs_table(symbol: str, day: date) -> list[str]:
    """The company numbers the lab's universe tables carry under the symbol in the month of the day."""
    found = set()
    for index in ("sp500", "sp400"):
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")), columns=["month", "ticker", "cik"])
        mine = table[(table["ticker"] == symbol) & (table["month"] == f"{day:%Y-%m}")]
        found |= {str(cik) for cik in mine["cik"].dropna()}
    return sorted(found)


def main() -> int:
    if {(event["key"], event["day"]) for event in EVENTS} != EXPECTED_DAYS or len(EVENTS) != len(EXPECTED_DAYS):
        print("STOP: the events are not the eight this script was written for. Nothing is written.")
        return 2
    if TABLE_NEW.exists() or TABLE_TRADES.exists():
        print("STOP: a terms table is already there. A table is never written over.")
        return 2
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))

    rows, new_rows, trading_rows = [], [], []
    for event in EVENTS:
        day, symbol = date.fromisoformat(event["day"]), event["symbol"]
        rates_there = [there(one) for one in event["rates"]]
        figures_there = [one["in_words"] or one["rate"] in one["says"] for one in event["rates"]]
        one_distribution = there(event.get("one_distribution_says"))
        symbol_there = there(event["symbol_says"])
        symbol_is_a_word = bool(event["symbol_says"]) and symbol in event["symbol_says"]["says"]
        on_the_list = next(((when, copy[symbol]) for when, copy in history if when >= day and symbol in copy), None)
        names = identity.names_agree(event["company"], [on_the_list[1][1]]) if on_the_list else None
        labs = in_the_labs_table(symbol, day)
        lacks = []
        if not all(rates_there):
            lacks.append("a rate sentence is not in its saved document")
        if not all(figures_there):
            lacks.append("a rate's figure is not in its own sentence")
        if len(event["rates"]) > 1:
            if event["key"] not in TWO_STEPS_ALLOWED:
                lacks.append("two rates are multiplied for an event the owner did not name")
            if not one_distribution:
                lacks.append("no saved sentence describes the two steps as one distribution")
        if event["symbol_says"] is not None:
            if not symbol_there or not symbol_is_a_word:
                lacks.append("no symbol in a saved sentence")
        elif labs != [event["cik"]]:
            lacks.append(f"no symbol in a saved sentence, and the lab's universe table does not carry {symbol} under {event['cik']} that month ({labs})")
        if not on_the_list:
            lacks.append("SEC's dated lists never carry the symbol from the day on")
        elif on_the_list[1][0] != event["cik"]:
            lacks.append(f"SEC's list carries the symbol under {on_the_list[1][0]}, not {event['cik']}")
        elif not names:
            lacks.append(f"the name on SEC's list ({on_the_list[1][1]!r}) shares no distinctive word with the filing's name")
        rate = product_text(event["rates"])
        row = {"key": event["key"], "day": event["day"], "kind": event["kind"], "company": event["company"], "symbol": symbol, "cik": event["cik"],
               "rate": rate, "rate_as_a_number": ratio(rate), "rate_is_approximate": bool(event.get("approximate")),
               "the_arithmetic": " x ".join(one["rate"] for one in event["rates"]) + f" = {rate}" if len(event["rates"]) > 1 else None,
               "rates": [{**one, "sentence_in_its_document": found, "figure_in_its_sentence": figure}
                         for one, found, figure in zip(event["rates"], rates_there, figures_there)],
               "one_distribution": {**event["one_distribution_says"], "sentence_in_its_document": one_distribution}
               if event.get("one_distribution_says") else None,
               "the_day": {**event["the_day_says"], "sentence_in_its_document": there(event["the_day_says"])} if event.get("the_day_says") else None,
               "symbol_sentence": {**event["symbol_says"], "sentence_in_its_document": symbol_there, "the_symbol_is_a_word_of_it": symbol_is_a_word}
               if event["symbol_says"] else None,
               "symbol_source": "a saved sentence" if event["symbol_says"] else THE_LABS_OWN_KEY,
               "the_labs_universe_table_carries_the_symbol_under": labs,
               "secs_list": {"first_copy_from_the_day": on_the_list[0].isoformat(), "cik": on_the_list[1][0], "name": on_the_list[1][1]}
               if on_the_list else None,
               "names_agree": names, "in_a_table": not lacks, "lacks": lacks}
        rows.append(row)
        if lacks:
            continue
        first = event["rates"][0]
        if event["kind"] == NEW:
            new_rows.append({"key": event["key"], "day": event["day"], "new_company": event["company"], "new_symbol": symbol, "rate": rate,
                             "rate_per_share_after_the_day": rate, "rate_accession": first["accession"], "says_rate": first["says"],
                             "symbol_accession": event["symbol_says"]["accession"], "says_symbol": event["symbol_says"]["says"],
                             "cik": on_the_list[1][0], "name_on_secs_list": on_the_list[1][1]})
        else:
            second = event["rates"][1] if len(event["rates"]) > 1 else None
            # the first rate written is the one a parent share gets directly; for two steps the table holds the product
            # and both sentences, the one-for-one step first
            trading_rows.append({"key": event["key"], "day": event["day"], "company": event["company"], "symbol": symbol, "rate": rate,
                                 "rate_is_approximate": "yes" if event.get("approximate") else "",
                                 "rate_accession": first["accession"], "says_rate": first["says"],
                                 "second_rate": second["rate"] if second else "", "second_rate_accession": second["accession"] if second else "",
                                 "says_second_rate": second["says"] if second else "",
                                 "says_one_distribution": event["one_distribution_says"]["says"] if second else "",
                                 "symbol_accession": event["symbol_says"]["accession"] if event["symbol_says"] else "",
                                 "says_symbol": event["symbol_says"]["says"] if event["symbol_says"] else "",
                                 "symbol_source": row["symbol_source"], "cik": on_the_list[1][0], "name_on_secs_list": on_the_list[1][1]})

    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "the cited terms of eight events, each sentence checked against its saved document; nothing is applied to a series",
           "events": len(rows), "in_a_table": len(new_rows) + len(trading_rows), "new_listings": len(new_rows),
           "companies_that_already_trade": len(trading_rows),
           "not_in_a_table": [(row["key"], row["day"], row["lacks"]) for row in rows if row["lacks"]],
           "tables": [TABLE_NEW.name, TABLE_TRADES.name], "each": rows}
    results.write_new(OUT, out, default=str)
    for path, columns, table in ((TABLE_NEW, COLUMNS_NEW, new_rows), (TABLE_TRADES, COLUMNS_TRADES, trading_rows)):
        with open(path, "x", encoding="utf-8", newline="\n") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
    guard.assert_scratch(paths.scratch_db())
    for row in rows:
        listed = f"{row['secs_list']['cik']} {row['secs_list']['name']!r} from {row['secs_list']['first_copy_from_the_day']}" if row["secs_list"] else "-"
        print(f"   {row['key']:5s} {row['day']} {row['kind']:30s} {row['symbol']:5s} rate {row['rate']:18s} | rate sentences in their documents "
              f"{[one['sentence_in_its_document'] for one in row['rates']]} | symbol: {row['symbol_source']} | SEC's list: {listed} | "
              f"{'IN A TABLE' if row['in_a_table'] else 'NOT: ' + '; '.join(row['lacks'])}"[:400])
    print(f"events {len(rows)} | new listings {len(new_rows)} | companies that already trade {len(trading_rows)} | not in a table "
          f"{len(rows) - len(new_rows) - len(trading_rows)}")
    print(f"wrote {OUT.name}, {TABLE_NEW.name} and {TABLE_TRADES.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
