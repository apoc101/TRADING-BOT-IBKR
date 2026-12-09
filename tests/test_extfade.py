"""The pre-market gap fade list (records only, under cross-check with the research loop)."""
import json

import numpy as np
import pandas as pd

from tradebot.pipeline import extfade

SW = {"strategies": [
    {"strategy": extfade.NAME, "tier": "small", "on": True, "expected_net": 0.036,
     "settings": {"entry": "open", "ext": 1.0, "gap": 0.1, "max_shares": None, "hold": 3, "stop": None}},
    {"strategy": extfade.NAME, "tier": "main", "on": False, "expected_net": 0.002,
     "settings": {"entry": "open", "ext": 0.5, "gap": 0.1, "max_shares": None, "hold": 1, "stop": None}},
    {"strategy": "other", "tier": "small", "on": True, "settings": {"hold": 5}}]}


class _Mkt:
    """Two sessions short of nothing: 14 days, three stocks (small tier, main tier, in no tier)."""
    def __init__(self):
        idx = pd.bdate_range("2026-11-16", periods=14)
        cols = ["SML", "BIG", "OUT"]
        self.dates, self.cols, self.T = idx, np.array(cols), 14
        close = pd.DataFrame(10.0, index=idx, columns=cols)
        rclose = pd.DataFrame(20.0, index=idx, columns=cols)          # a 2-for-1 split since: raw price is double
        vol = pd.DataFrame(1000.0, index=idx, columns=cols)
        self.df = {"volume": vol, "close": close, "rclose": rclose}
        self.rc = rclose.to_numpy()
        self.small = np.zeros((14, 3), bool); self.small[:, 0] = True
        self.main = np.zeros((14, 3), bool); self.main[:, 1] = True


def test_universe_uses_unadjusted_volume_and_price_for_stocks_in_a_tier():
    u = extfade.universe(_Mkt())
    assert u["signal_date"] == "2026-12-03" and set(u["stocks"]) == {"SML", "BIG"}
    assert u["stocks"]["SML"] == {"tier": "small", "avg_vol": 500.0, "prev_close": 20.0}      # 1000 adjusted shares = 500 raw
    assert u["stocks"]["BIG"]["tier"] == "main"


def _bar(sym, ny, c, v):
    return (sym, pd.Timestamp(ny, tz="America/New_York").tz_convert("UTC").isoformat(), c, v)


class _Alp:
    def __init__(self, rows):
        self.rows, self.calls = rows, []

    def bars_page(self, params):
        self.calls.append(dict(params))
        want = set(params["symbols"].split(","))
        out = {}
        for sym, t, c, v in self.rows:
            if sym in want:
                out.setdefault(sym, []).append({"t": t, "c": c, "v": v})
        return {"bars": out}


def _state(tmp_path, stocks):
    (tmp_path / "shadow").mkdir(exist_ok=True)
    (tmp_path / "shadow" / "switch_extfade_universe.json").write_text(json.dumps({"signal_date": "2026-12-04", "stocks": stocks}))


STOCKS = {"FADE": {"tier": "small", "avg_vol": 1000.0, "prev_close": 10.0}, "THIN": {"tier": "small", "avg_vol": 1000.0, "prev_close": 10.0},
          "DOWN": {"tier": "small", "avg_vol": 1000.0, "prev_close": 10.0}, "NEAR": {"tier": "small", "avg_vol": 1000.0, "prev_close": 10.0},
          "MAIN": {"tier": "main", "avg_vol": 1000.0, "prev_close": 10.0}, "TJX": {"tier": "main", "avg_vol": 1000.0, "prev_close": 10.0},
          "AUCT": {"tier": "small", "avg_vol": 1000.0, "prev_close": 10.0}}
BARS = [
    _bar("FADE", "2026-12-04 17:15", 10.5, 300), _bar("FADE", "2026-12-04 16:15", 10.2, 5000),      # the 16:00 hour never counts
    _bar("FADE", "2026-12-07 04:00", 11.0, 400), _bar("FADE", "2026-12-07 08:45", 12.0, 400),       # 1,100 = 1.1x, gap +20%
    _bar("THIN", "2026-12-07 08:00", 12.0, 500),                                                    # gap +20% but 0.5x volume
    _bar("DOWN", "2026-12-07 08:00", 8.0, 2000),                                                    # volume, but the gap is down
    _bar("NEAR", "2026-12-07 08:30", 10.9, 800),                                                    # 0.8x and +9%: watch list
    _bar("MAIN", "2026-12-07 07:00", 11.5, 600),                                                    # main needs 0.5x: a signal, part off
    _bar("TJX", "2026-12-07 07:00", 12.0, 5000),
    _bar("AUCT", "2026-12-04 19:45", 10.0, 600), _bar("AUCT", "2026-12-05 08:00", 13.0, 900),       # Saturday prints are not today's
]


def test_scan_matches_the_research_rule_and_adds_no_picks(tmp_path):
    _state(tmp_path, STOCKS)
    alp = _Alp(BARS)
    assert extfade.scan(tmp_path, pd.Timestamp("2026-12-07 09:01", tz="America/New_York"), alp, SW) is None      # last bar not out yet
    assert extfade.scan(tmp_path, pd.Timestamp("2026-12-07 09:31", tz="America/New_York"), alp, SW) is None      # the open has gone
    out = extfade.scan(tmp_path, pd.Timestamp("2026-12-07 09:16", tz="America/New_York"), alp, SW, excluded=["TJX"])
    sig = {r["symbol"]: r for r in out["signals"]}
    assert set(sig) == {"FADE", "MAIN"} and [r["symbol"] for r in out["near"]] == ["NEAR"]
    assert sig["FADE"]["ext_ratio"] == 1.1 and sig["FADE"]["pm_gap"] == 0.2 and sig["FADE"]["pm_px"] == 12.0 and sig["FADE"]["on"] is True
    assert sig["MAIN"]["on"] is False and out["universe"] == 6 and out["status"].startswith("cross-check")
    p = alp.calls[0]
    assert p["feed"] == "sip" and p["adjustment"] == "raw" and p["timeframe"] == "15Min" and "TJX" not in p["symbols"]
    assert p["start"].startswith("2026-12-04T22:00") and p["end"].startswith("2026-12-07T13:59:59")
    assert extfade.scan(tmp_path, pd.Timestamp("2026-12-07 09:20", tz="America/New_York"), alp, SW) is None      # once a day
    log = pd.read_csv(tmp_path / "shadow" / "switch_extfade_log.csv")
    assert len(log) == 1 and log["small_signals"][0] == "FADE" and log["main_signals"][0] == "MAIN"


def test_scan_needs_a_fresh_universe_and_settings(tmp_path):
    now = pd.Timestamp("2026-12-07 09:16", tz="America/New_York")
    assert extfade.scan(tmp_path, now, _Alp(BARS), SW) is None                                   # no universe file
    _state(tmp_path, STOCKS)
    assert extfade.scan(tmp_path, pd.Timestamp("2026-12-15 09:16", tz="America/New_York"), _Alp(BARS), SW) is None   # too old
    out = extfade.scan(tmp_path, now, _Alp(BARS), None)                                          # no research table: no rule to apply
    assert out["signals"] == [] and out["near"] == []
    assert extfade.passes({"ext_ratio": 2.0, "pm_gap": 0.5}, {"ext": 1.0, "gap": 0.1, "gap_max": 0.25}) is False      # over the cap


def test_compare_with_the_research_list_only_for_the_same_day(tmp_path):
    _state(tmp_path, STOCKS)
    extfade.scan(tmp_path, pd.Timestamp("2026-12-07 09:16", tz="America/New_York"), _Alp(BARS), SW)
    assert extfade.compare(tmp_path, SW) is None and extfade.agreement(tmp_path) is None          # nothing published yet
    assert extfade.compare(tmp_path, {**SW, "ext_signals": {"entry_date": "2026-12-04", "small": ["FADE"]}}) is None
    res = extfade.compare(tmp_path, {**SW, "ext_signals": {"entry_date": "2026-12-07", "small": ["FADE"], "main": ["MAIN", "XTRA"]}})
    assert res["tiers"]["small"]["same"] is True and res["tiers"]["main"]["same"] is False
    extfade.compare(tmp_path, {**SW, "ext_signals": {"entry_date": "2026-12-07", "small": ["FADE"], "main": ["MAIN", "XTRA"]}})   # a rerun
    chk = pd.read_csv(tmp_path / "shadow" / "switch_extfade_check.csv")
    assert len(chk) == 2 and chk.loc[chk["tier"] == "main", "research_only"].iloc[0] == "XTRA"
    assert extfade.agreement(tmp_path) == {"days": 1, "days_same": 0, "last": "2026-12-07"}
    # the research list for the 7th can arrive after the bot has already made the list for the 8th
    (tmp_path / "shadow" / "switch_extfade_check.csv").unlink()
    (tmp_path / "shadow" / "switch_extfade.json").write_text(json.dumps({"for_session": "2026-12-08", "signals": []}))
    late = extfade.compare(tmp_path, {**SW, "ext_signals": {"entry_date": "2026-12-07", "small": ["FADE"], "main": ["MAIN", "TJX"]}})   # no exclusions in this fixture
    assert late["date"] == "2026-12-07" and late["tiers"]["small"]["same"] and late["tiers"]["main"]["same"]


class _Crawler:
    configured = True

    def __init__(self, body):
        self.body, self.calls = body, []

    def get(self, path, **params):
        self.calls.append((path, params))
        return self.body


def test_crawler_check_compares_the_9am_gappers_once_a_day(tmp_path):
    _state(tmp_path, STOCKS)
    out = extfade.scan(tmp_path, pd.Timestamp("2026-12-07 09:16", tz="America/New_York"), _Alp(BARS), SW, excluded=["TJX"])
    assert [r["symbol"] for r in out["gappers"]] == ["FADE", "THIN", "MAIN"]          # 20%, 20%, 15% (NEAR is +9%)
    assert extfade.crawler_check(tmp_path, _Crawler({"complete": False, "gaps": []})) is None      # not finished yet
    body = {"complete": True, "gaps": [{"symbol": "FADE", "gap": 0.21}, {"symbol": "MAIN", "gap": 0.15},
                                       {"symbol": "NEAR", "gap": 0.105},          # borderline: not a miss
                                       {"symbol": "OTHER", "gap": 0.5}]}          # not in the scan's universe
    c = _Crawler(body)
    row = extfade.crawler_check(tmp_path, c)
    assert c.calls == [("/api/bot/premarket", {"date": "2026-12-07"})]
    assert row["both"] == 2 and row["bot_only"] == "THIN" and row["crawler_only"] == "" and row["borderline"] == 1
    assert row["same"] is False and row["median_gap_diff_pct"] == 0.5
    assert extfade.crawler_check(tmp_path, c) is None and len(c.calls) == 1             # once a day
