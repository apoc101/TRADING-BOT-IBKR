"""Offline checks for research/news_history/fundamentals_backfill.py (no network)."""
import csv
import gzip
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "news_history"))
import fundamentals_backfill as fb  # noqa: E402


def _rows(p):
    with gzip.open(p, "rt") as fh:
        return list(csv.DictReader(fh))


def test_facts_keeps_first_filed_quarter_and_year_only(tmp_path, monkeypatch):
    rev = [
        {"start": "2023-01-01", "end": "2023-03-31", "val": 10, "filed": "2023-05-01", "form": "10-Q", "fy": 2023, "fp": "Q1"},
        {"start": "2023-01-01", "end": "2023-03-31", "val": 12, "filed": "2024-05-01", "form": "10-Q", "fy": 2024, "fp": "Q1"},
        {"start": "2023-01-01", "end": "2023-06-30", "val": 20, "filed": "2023-08-01", "form": "10-Q", "fy": 2023, "fp": "Q2"},
        {"start": "2023-01-01", "end": "2023-12-31", "val": 40, "filed": "2024-02-01", "form": "10-K", "fy": 2023, "fp": "FY"},
        {"start": "2023-01-01", "end": "2023-03-31", "val": 99, "filed": "2023-04-01", "form": "8-K"},
    ]
    js = {"facts": {"us-gaap": {"Revenues": {"units": {"USD": rev}}},
                    "dei": {"EntityPublicFloat": {"units": {"USD": [{"end": "2023-06-30", "val": 5e8, "filed": "2024-02-01", "form": "10-K"}]}}}}}
    zp = tmp_path / "companyfacts.zip"
    with zipfile.ZipFile(zp, "w") as z:
        z.writestr("CIK0000000042.json", json.dumps(js))
    monkeypatch.setattr(fb, "download", lambda url, dest: zp)
    fb.facts(tmp_path / "out", tmp_path, {42: "ABC"}, 2015)
    r = _rows(tmp_path / "out" / "facts" / "Revenues.csv.gz")
    assert [(x["end"], x["val"]) for x in r] == [("2023-03-31", "10"), ("2023-12-31", "40")]   # first filed; no 6-month YTD; no 8-K
    f = _rows(tmp_path / "out" / "facts" / "EntityPublicFloat.csv.gz")
    assert f[0]["ticker"] == "ABC" and float(f[0]["val"]) == 5e8


def test_sp500_spells(tmp_path, monkeypatch):
    import pytest
    pytest.importorskip("lxml")
    html = """<table><tr><th>Symbol</th><th>Security</th></tr><tr><td>AAA</td><td>a</td></tr><tr><td>BRK.B</td><td>b</td></tr></table>
    <table><tr><th>Effective Date</th><th colspan=2>Added</th><th colspan=2>Removed</th><th>Reason</th></tr>
    <tr><th></th><th>Ticker</th><th>Security</th><th>Ticker</th><th>Security</th><th></th></tr>
    <tr><td>March 1, 2024</td><td>AAA</td><td>a</td><td>OLD</td><td>o</td><td>cap</td></tr></table>"""

    class R:
        text = html
    monkeypatch.setattr(fb, "get", lambda url: R())
    fb.sp500(tmp_path / "sec")
    sp = {(r["ticker"], r["start"], r["end"]) for r in csv.DictReader(open(tmp_path / "index" / "sp500_members.csv"))}
    assert sp == {("AAA", "2024-03-01", ""), ("BRK-B", "", ""), ("OLD", "", "2024-03-01")}


def test_sp500_snapshots_spells(tmp_path, monkeypatch):
    import requests

    class R:
        def __init__(self, js=None, text=""):
            self._js, self.text = js, text

        def json(self):
            return self._js
    csvtxt = 'date,tickers\n2020-01-02,"AAA,BBB"\n2021-03-01,"AAA,CCC"\n2022-05-02,"CCC,BRK.B"\n'

    def fake(url, timeout=0):
        if "api.github.com" in url:
            return R(js=[{"name": "S&P 500 Historical Components & Changes(01-01-2026).csv"}, {"name": "README.md"},
                        {"name": "S&P 500 Historical Components & Changes.csv"},
                        {"name": "S&P 500 Historical Components & Changes(12-30-2024).csv"}])
        assert "01-01-2026" in url or "api.github.com" in url
        return R(text=csvtxt)
    monkeypatch.setattr(requests, "get", fake)
    fb.sp500_snapshots(tmp_path / "sec")
    sp = {(r["ticker"], r["start"], r["end"]) for r in csv.DictReader(open(tmp_path / "index" / "sp500_members.csv"))}
    assert sp == {("AAA", "2020-01-02", "2022-05-02"), ("BBB", "2020-01-02", "2021-03-01"), ("CCC", "2021-03-01", ""),
                  ("BRK-B", "2022-05-02", "")}


def test_forms_keeps_listed_event_forms_only(tmp_path, monkeypatch):
    rec = {"form": ["10-12B", "8-K", "NT 10-K", "S-8"], "filingDate": ["2024-03-01", "2024-03-02", "2014-01-05", "2024-06-01"],
           "acceptanceDateTime": ["2024-03-01T21:05:00.000Z", "", "", "2024-06-01T12:00:00.000Z"],
           "accessionNumber": ["a1", "a2", "a3", "a4"]}
    zp = tmp_path / "submissions.zip"
    with zipfile.ZipFile(zp, "w") as z:
        z.writestr("CIK0000000042.json", json.dumps({"filings": {"recent": rec}}))
        z.writestr("CIK0000000043.json", json.dumps({"filings": {"recent": rec}}))      # no ticker: skipped
    monkeypatch.setattr(fb, "download", lambda url, dest: zp)
    (tmp_path / "out").mkdir()
    fb.forms(tmp_path / "out", tmp_path, {42: "ABC"}, 2015)
    r = _rows(tmp_path / "out" / "forms_extra.csv.gz")
    assert [(x["form"], x["filing_date"], x["accepted"]) for x in r] == [
        ("10-12B", "2024-03-01", "2024-03-01T21:05:00"), ("S-8", "2024-06-01", "2024-06-01T12:00:00")]   # no 8-K, no pre-2015
