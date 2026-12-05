"""Pre-market passes (09:00-09:29 New York) record gappers, news and earnings, and never trade."""
import json

import pandas as pd
import yaml

from tradebot.paper.run import ROOT, Trader

NY = "America/New_York"


class FakeAlpaca:
    def __init__(self, now):
        self.now, self.orders = now, []

    def clock(self):
        return {"is_open": False, "next_open": pd.Timestamp("2026-12-07 09:30", tz=NY).isoformat()}

    def bars(self, symbols, timeframe, start, end=None, feed="sip", adjustment="raw"):
        t0 = pd.Timestamp("2026-12-07 08:00", tz=NY).tz_convert("UTC")
        return pd.DataFrame({"symbol": ["AAA", "AAA", "BBB"], "t": [t0, t0 + pd.Timedelta(minutes=15), t0],
                             "o": [100, 104, 50], "h": [105, 106, 50], "l": [100, 103, 48], "c": [104, 105, 48],
                             "v": [1000, 2000, 500], "vw": [103, 105, 49]})

    def latest(self, symbols):
        return {}, {"AAA": {"p": 106.0, "t": self.now.tz_convert("UTC").isoformat()},          # newer than the SIP bar
                    "CCC": {"p": 20.0, "t": "2026-12-04T20:59:00Z"}}                              # Friday's trade: not pre-market

    def submit(self, **o):
        self.orders.append(o)
        raise AssertionError("pre-market must never send an order")


def _trader(tmp_path, now):
    cfg = yaml.safe_load(open(ROOT / "config" / "paper.yaml"))
    rules = {"universe": {"excluded_symbols": ["TJX"]}}
    day = tmp_path / "days" / "2026-12-07"
    day.mkdir(parents=True)
    pd.DataFrame({"symbol": ["AAA", "BBB", "CCC", "TJX"], "score": [80, 60, 50, 90], "eligible": [True, True, True, False],
                  "close": [100.0, 50.0, 20.0, 90.0], "dollar_vol": 1e8, "score_date": "2026-12-04", "liq_q": 1}).to_csv(day / "scores.csv", index=False)
    return Trader(tmp_path, FakeAlpaca(now), cfg, rules, now=now)


def test_premarket_records_gappers_and_never_trades(tmp_path):
    now = pd.Timestamp("2026-12-07 09:16", tz=NY).tz_convert("UTC")
    tr = _trader(tmp_path, now)
    tr.run()
    df = pd.read_csv(tr.day_dir / "premarket.csv").set_index("symbol")
    assert list(df.index) == ["AAA", "BBB", "CCC"]                     # biggest gap first; TJX is never listed
    assert df.loc["AAA", "premarket_price"] == 106.0 and df.loc["AAA", "source"] == "iex" and df.loc["AAA", "gap_pct"] == 6.0
    assert df.loc["BBB", "gap_pct"] == -4.0 and df.loc["BBB", "source"] == "sip"
    assert pd.isna(df.loc["CCC", "premarket_price"])                   # Friday's last trade is not a pre-market price
    ev = [json.loads(x) for x in (tr.day_dir / "events.jsonl").read_text().splitlines()]
    pm = [e for e in ev if e["kind"] == "premarket"][0]
    assert pm["gappers_up"] == 1 and pm["gappers_down"] == 1 and pm["top_up"] == ["AAA +6.0%"]
    assert not tr.alp.orders and not any(e["kind"] in ("signal", "entry") for e in ev)


def test_too_early_is_just_closed(tmp_path):
    now = pd.Timestamp("2026-12-07 08:46", tz=NY).tz_convert("UTC")
    tr = _trader(tmp_path, now)
    tr.run()
    assert not (tr.day_dir / "premarket.csv").exists()
