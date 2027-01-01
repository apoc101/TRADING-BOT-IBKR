"""Offline checks for research/news_history/fails_backfill.py (no network)."""
import csv
import gzip
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "news_history"))
import fails_backfill as fb  # noqa: E402


def _rows(p):
    with gzip.open(p, "rt") as fh:
        return list(csv.DictReader(fh))


FTD = """SETTLEMENT DATE|CUSIP|SYMBOL|QUANTITY (FAILS)|DESCRIPTION|PRICE
20240102|000000001|ABC|25000|ABC CORP COM|4.25
20240102|000000002|XYZ|900|XYZ INC|10.00
20240103|000000003|BAD SYM!|50000|ODD|1.00
20240103|000000001|ABC|12000|ABC CORP COM|.
Trailer record count 4
Trailer total quantity of shares 87900
"""


def test_ftd_known_dates_are_after_the_sec_posts_the_file():
    assert fb.ftd_known(2024, 1, "a") == "2024-02-05"      # days 1-15: posted about the end of the month
    assert fb.ftd_known(2024, 1, "b") == "2024-02-22"      # days 16-31: posted about the 15th of the next month
    assert fb.ftd_known(2024, 12, "b") == "2025-01-22"


def test_parse_ftd_keeps_big_balances_and_maps_every_cusip():
    cus = {}
    rows = fb.parse_ftd(FTD, "2024-02-05", cus)
    assert rows == [["2024-01-02", "ABC", 25000, "4.2500", "2024-02-05"], ["2024-01-03", "ABC", 12000, "", "2024-02-05"]]
    assert cus["000000001|ABC"] == ["2024-01-02", "2024-01-03"] and "000000002|XYZ" in cus   # small rows still map
    assert not any("BAD" in k for k in cus)


def test_ftd_writes_year_files(tmp_path, monkeypatch):
    monkeypatch.setattr(fb, "ftd_file", lambda y, m, h: FTD if (y, m, h) == (date.today().year, 1, "a") else None)
    monkeypatch.setattr(fb.time, "sleep", lambda s: None)
    fb.ftd(tmp_path, date.today().year)
    r = _rows(tmp_path / f"ftd_{date.today().year}.csv.gz")
    assert [x["symbol"] for x in r] == ["ABC", "ABC"] and r[0]["known"].endswith("-02-05")
    assert len(_rows(tmp_path / "cusip_ticker.csv.gz")) == 2


def test_parse_threshold_reads_both_layouts():
    nasdaq = ("Symbol|Security Name|Market Category|Reg SHO Threshold Flag|Rule 3210|Filler\n"
              "AARD|AARDVARK THERAPEUTICS INC COM|Q|Y|N|\nONLY3210|SOMETHING|Q|N|Y|\nZNB|ZETA NETWORK GROUP|S|Y|N|\n20261103230004\n")
    assert fb.parse_threshold(nasdaq) == ["AARD", "ZNB"]
    nyse = "Symbol|Security Name|Market Category|Reg SHO Threshold Flag|Filler\nBRK B|BERKSHIRE|N|Y|\nGME|GAMESTOP|N|Y|\n"
    assert fb.parse_threshold(nyse) == ["BRK.B", "GME"]
    assert fb.parse_threshold("<html>Not found</html>") == []


def test_threshold_writes_rows(tmp_path, monkeypatch):
    def fake(url, params=None):
        if "nasdaqth" in url:
            return "Symbol|Security Name|Market Category|Reg SHO Threshold Flag|Rule 3210|Filler\nAARD|A|Q|Y|N|\n20260101\n"
        return "Symbol|Security Name\nGME|GAMESTOP\n" if params["market"] == "NYSE" else None
    monkeypatch.setattr(fb, "_fetch", fake)
    fb.threshold(tmp_path, date.today().year)
    r = _rows(tmp_path / "threshold.csv.gz")
    assert {(x["symbol"], x["market"]) for x in r} == {("AARD", "nasdaq"), ("GME", "nyse")}


def test_threshold_drops_a_source_that_never_answers(tmp_path, monkeypatch):
    calls = {"nasdaq": 0, "nyse": 0}

    def fake(url, params=None):
        if "nasdaqth" in url:
            calls["nasdaq"] += 1
            return "Symbol|Security Name|Market Category|Reg SHO Threshold Flag|Rule 3210|Filler\n20260101\n"   # empty list
        calls["nyse"] += 1
        return "<html>blocked</html>"
    monkeypatch.setattr(fb, "_fetch", fake)
    monkeypatch.setattr(fb, "GIVE_UP", 50)
    fb.threshold(tmp_path, date.today().year - 2)
    assert calls["nasdaq"] > 500                       # empty lists are real files: the source is kept
    assert calls["nyse"] <= 3 * 80                     # each NYSE market is dropped after ~50 misses (chunks of 40)
    assert _rows(tmp_path / "threshold.csv.gz") == []
