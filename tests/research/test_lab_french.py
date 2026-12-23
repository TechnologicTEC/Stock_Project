"""The known factors (research.lab.french; PROGRAM.md Section 6.2, item 10: "Exposure to standard factors (market,
size, value, profitability, investment, momentum from the Kenneth French Data Library)"; the owner, 12 Dec 2026, session
3: "A loader, tests first. Every report states the download date, since the library revises past values: a known
limit.").

Made-up files in the library's own layout (a few lines of words, a line of column names, daily rows, a copyright
line). Nothing here reads the real files or makes a call."""
from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import date

import pytest

from research.lab import french, paths

FIVE = """This file was created by using the 202609 CRSP database.
The Tbill return is the simple daily rate that, over the number of trading days
compounds to 1-month TBill rate.

,Mkt-RF,SMB,HML,RMW,CMA,RF
20240102,   -0.67,    0.02,   -0.35,    0.03,    0.13,    0.021
20240103,    0.79,   -0.26,    0.26,   -0.07,   -0.20,    0.021
20240104,    0.10,    0.11,    0.12,    0.13,    0.14,    0.021
20240105,  -99.99,    0.11,    0.12,    0.13,    0.14,    0.021

Copyright 2026 Eugene F. Fama and Kenneth R. French
"""
MOMENTUM = """This file was created by using the 202609 CRSP database.  It
contains a momentum factor, constructed from six value-weight portfolios formed
Missing data are indicated by -99.99 or -999.

,Mom
20231229,    0.50
20240102,    0.56
20240103,   -0.44
20240105,    0.31

Copyright 2026 Eugene F. Fama and Kenneth R. French
"""
MOMENTUM = MOMENTUM.replace(",Mom\n", ",Mom   \n")            # the real file's line of column names ends in spaces


def _folder(tmp_path, *, five: str = FIVE, momentum: str = MOMENTUM, stamp: str = "2026-12-07T22:49:43+00:00"):
    """The two zips and their manifest, as research.lab.downloads leaves them."""
    folder = tmp_path / "french"
    folder.mkdir(parents=True, exist_ok=True)
    entries = []
    for name, text in ((french.FILES[0], five), (french.FILES[1], momentum)):
        with zipfile.ZipFile(folder / name, "w") as archive:
            archive.writestr(name.replace("_CSV.zip", ".csv"), text.encode("latin-1"))
        body = (folder / name).read_bytes()
        entries.append({"file": name, "url": f"https://example.invalid/{name}", "what": "made up", "downloaded_at_utc": stamp,
                        "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    manifest = folder / "MANIFEST.json"
    manifest.write_text(json.dumps({"files": entries}), encoding="utf-8")
    return folder, manifest


def test_the_six_factors_of_item_10_and_the_two_files_they_are_in():
    assert french.FACTORS == ("Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom")
    assert french.FILES == ("F-F_Research_Data_5_Factors_2x3_daily_CSV.zip", "F-F_Momentum_Factor_daily_CSV.zip")
    assert french.NAMES == {"Mkt-RF": "market", "SMB": "size", "HML": "value", "RMW": "profitability", "CMA": "investment", "Mom": "momentum"}


def test_a_days_six_factors_are_read_in_percent_and_the_risk_free_rate_is_not_one_of_them(tmp_path):
    table = french.read(*_folder(tmp_path))

    assert table.days[date(2024, 1, 2)] == {"Mkt-RF": -0.67, "SMB": 0.02, "HML": -0.35, "RMW": 0.03, "CMA": 0.13, "Mom": 0.56}
    assert table.days[date(2024, 1, 3)] == {"Mkt-RF": 0.79, "SMB": -0.26, "HML": 0.26, "RMW": -0.07, "CMA": -0.20, "Mom": -0.44}
    assert all("RF" not in found for found in table.days.values())


def test_only_a_day_with_all_six_is_handed_over(tmp_path):
    """29 December 2023 is in the momentum file only; 4 January 2024 in the five-factor file only; on 5 January the
    market factor carries the library's mark for a missing value."""
    table = french.read(*_folder(tmp_path))

    assert sorted(table.days) == [date(2024, 1, 2), date(2024, 1, 3)]
    assert table.left_out == {"2023-12-29": "not in both files", "2024-01-04": "not in both files", "2024-01-05": "a missing value: Mkt-RF"}


def test_the_words_before_the_rows_and_the_copyright_line_are_not_rows(tmp_path):
    table = french.read(*_folder(tmp_path))

    assert table.rows_read == {french.FILES[0]: 4, french.FILES[1]: 4}
    assert table.vintage == {french.FILES[0]: "202609", french.FILES[1]: "202609"}       # "created by using the 202609 CRSP database"


def test_the_download_date_is_the_manifests_and_is_said_in_utc_and_in_nz_time(tmp_path):
    table = french.read(*_folder(tmp_path))

    source = table.source
    assert source["library"] == "the Kenneth French Data Library"
    assert source["downloaded_utc"] == "2026-12-07T22:49:43+00:00" and source["downloaded_nz"] == "8 December 2026, 11:49am NZ"
    assert [one["file"] for one in source["files"]] == list(french.FILES)
    assert all(one["downloaded_at_utc"] == "2026-12-07T22:49:43+00:00" and len(one["sha256"]) == 64 for one in source["files"])
    assert source["known_limit"] == french.KNOWN_LIMIT and "revises past values" in french.KNOWN_LIMIT
    assert source["crsp_vintage"] == "202609"


def test_two_files_downloaded_at_different_times_give_the_earlier_and_say_both(tmp_path):
    folder, manifest = _folder(tmp_path)
    told = json.loads(manifest.read_text(encoding="utf-8"))
    told["files"][1]["downloaded_at_utc"] = "2026-12-07T22:49:44+00:00"
    manifest.write_text(json.dumps(told), encoding="utf-8")

    source = french.read(folder, manifest).source

    assert source["downloaded_utc"] == "2026-12-07T22:49:43+00:00"
    assert [one["downloaded_at_utc"] for one in source["files"]] == ["2026-12-07T22:49:43+00:00", "2026-12-07T22:49:44+00:00"]


def test_a_file_that_is_not_the_one_the_manifest_names_is_refused(tmp_path):
    folder, manifest = _folder(tmp_path)
    with zipfile.ZipFile(folder / french.FILES[1], "w") as archive:
        archive.writestr("F-F_Momentum_Factor_daily.csv", MOMENTUM.replace("0.56", "9.99").encode("latin-1"))

    with pytest.raises(french.NotTheDownloadedFile, match="F-F_Momentum_Factor_daily_CSV.zip.*is not the file the manifest names"):
        french.read(folder, manifest)


def test_a_file_the_manifest_does_not_hold_or_that_is_not_there_is_an_error(tmp_path):
    folder, manifest = _folder(tmp_path)
    told = json.loads(manifest.read_text(encoding="utf-8"))
    manifest.write_text(json.dumps({"files": told["files"][:1]}), encoding="utf-8")
    with pytest.raises(french.NotTheDownloadedFile, match="the manifest does not hold"):
        french.read(folder, manifest)

    manifest.write_text(json.dumps(told), encoding="utf-8")
    (folder / french.FILES[0]).unlink()
    with pytest.raises(paths.DataMissingError):
        french.read(folder, manifest)


def test_a_file_with_no_line_of_column_names_or_another_set_of_columns_is_an_error(tmp_path):
    with pytest.raises(ValueError, match="columns"):
        french.read(*_folder(tmp_path, five=FIVE.replace(",Mkt-RF,SMB,HML,RMW,CMA,RF", ",Mkt-RF,SMB,HML,RF")))
    with pytest.raises(ValueError, match="columns"):
        french.read(*_folder(tmp_path, momentum=MOMENTUM.replace(",Mom   \n", "")))


def test_the_labs_own_files_are_in_the_data_folder_and_held_to_the_repositorys_manifest(tmp_path, monkeypatch):
    monkeypatch.setenv("RESEARCH_DATA_ROOT", str(tmp_path))

    assert french.folder() == tmp_path / "raw" / "french"
    assert french.MANIFEST.name == "MANIFEST.json" and french.MANIFEST.parent.name == "french"
    assert french.MANIFEST.parts[-5:-1] == ("research", "data", "raw", "french")              # the working copy's own copy, in git
    assert {entry["file"] for entry in json.loads(french.MANIFEST.read_text(encoding="utf-8"))["files"]} == set(french.FILES)
