"""Replay one synthetic trading pass through the paper trader with a fake broker and compare every
decision it logs with a golden record taken from the code BEFORE the setup/decision/executor split
(phase 2 of the pipeline plan). If a refactor changes a single decision, this fails.

The pass covers: a clean buy with its random benchmark, TJX (excluded), a score below 70, a stock not
eligible, a stock already traded today, a stock held short by the squeeze test, a duplicate signal
already seen, a stale quote (unresolved), and the size cap.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from tradebot.paper.run import ROOT, Trader

GOLDEN = Path(__file__).parent / "golden" / "stage_replay_events.json"
NOW = pd.Timestamp("2026-12-04 16:05:30", tz="UTC")           # 11:05 New York: bars 0-5 complete


class FakeAlpaca:
    """Just enough of the Alpaca client for one entry pass. Every order fills at its limit."""

    def __init__(self, quotes, trades):
        self.q, self.t, self.orders, self.n = quotes, trades, {}, 0

    def latest(self, symbols):
        return {s: self.q[s] for s in symbols if s in self.q}, {s: self.t[s] for s in symbols if s in self.t}

    def submit(self, **o):
        self.n += 1
        oid = f"o{self.n}"
        px = o.get("limit_price") or o.get("stop_price")
        filled = o["type"] == "limit"
        self.orders[oid] = dict(id=oid, status="filled" if filled else "accepted", type=o["type"],
                                filled_qty=o["qty"] if filled else "0", filled_avg_price=px if filled else None,
                                filled_at=str(NOW), symbol=o["symbol"], side=o["side"], qty=o["qty"])
        return self.orders[oid]

    def wait_final(self, oid, seconds):
        return self.orders[oid]

    def order(self, oid):
        return self.orders[oid]

    def cancel(self, oid):
        pass


def _bars(sym, closes):
    open_utc = pd.Timestamp("2026-12-04 14:30", tz="UTC")
    n = len(closes)
    c = np.array(closes, float)
    return pd.DataFrame({"symbol": sym, "t": [open_utc + pd.Timedelta(minutes=15 * k) for k in range(n)],
                         "o": c, "h": c * 1.002, "l": c * 0.998, "c": c, "v": 1000.0, "vw": 100.0,
                         "src": ["sip"] * (n - 1) + ["iex"], "bar": range(n)})


@pytest.fixture
def setup_pass(tmp_path, monkeypatch):
    cfg = yaml.safe_load(open(ROOT / "config" / "paper.yaml"))
    rules = {"universe": {"excluded_symbols": ["TJX"]},
             "risk": {"bad_week_pct": 5, "pause_drawdown_pct": 10, "stop_drawdown_pct": 15, "pause_days": 5, "half_size_weeks": 2}}
    from tradebot import execution
    monkeypatch.setattr(execution, "rules_version", lambda: "test")
    monkeypatch.setattr("tradebot.paper.logic.tier_limits", lambda r, b, g: {"max_positions": 3, "max_new_per_day": 4})
    monkeypatch.setattr("tradebot.paper.logic.account_limits", lambda *a, **k: (None, 1.0))
    reclaim = [100, 99.5, 99, 97, 98, 100.5]                       # 3% under VWAP at bar 3, back above at bar 5
    syms = ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF", "GGG", "TJX", "HHH"]
    bars = {s: _bars(s, reclaim) for s in syms}
    sc = pd.DataFrame({"score": [90, 85, 60, 95, 80, 75, 72, 99, 88], "eligible": [True] * 9,
                       "close": [100.0] * 9, "liq_q": [2] * 9, "evening_score": [70] * 9}, index=syms)
    sc.loc["DDD", "eligible"] = False
    rnd = ["R1", "R2", "R3", "R4", "R5"]
    sc = pd.concat([sc, pd.DataFrame({"score": [10, 20, 30, 40, 50], "eligible": True, "close": 100.0, "liq_q": 2,
                                      "evening_score": 0}, index=rnd)])
    fresh = (NOW - pd.Timedelta(seconds=5)).isoformat()
    q = {s: dict(ap=100.0, bp=99.95, as_=0, t=fresh) for s in syms + rnd}
    for s in q:
        q[s]["as"] = 500
    q["GGG"]["t"] = (NOW - pd.Timedelta(minutes=10)).isoformat()   # stale quote -> unresolved, never guessed
    q["HHH"]["as"] = 30                                            # 10% of 30 shown = 3 shares
    t = {s: dict(p=100.0, t=fresh) for s in syms + rnd}
    t["GGG"]["t"] = q["GGG"]["t"]
    state = tmp_path
    (state / "squeeze").mkdir()
    (state / "squeeze" / "state.json").write_text(json.dumps({"positions": [{"symbol": "FFF"}]}))
    st = {"positions": [], "date": "2026-12-04", "traded": ["EEE"], "seen": ["CCC@5"]}
    (state / "state.json").write_text(json.dumps(st))
    monkeypatch.setattr(pd.Timestamp, "now", classmethod(lambda cls, tz=None: NOW.tz_convert(tz) if tz else NOW.tz_localize(None)))
    tr = Trader(state, FakeAlpaca(q, t), cfg, rules, now=NOW)
    return tr, bars, sc


def _decisions(tr):
    ev = [json.loads(x) for x in (tr.day_dir / "events.jsonl").read_text().splitlines()]
    keep = []
    for e in ev:
        e.pop("time", None)
        e.pop("rules_version", None)
        if e["kind"] == "setup":                                   # new record from the split: not a decision
            continue
        keep.append(e)
    return keep


def test_entry_pass_matches_golden(setup_pass):
    tr, bars, sc = setup_pass
    tr.enter(bars, sc)
    got = {"events": _decisions(tr), "positions": [{k: p[k] for k in ("sleeve", "symbol", "qty", "entry", "stop_price", "matched_to")}
                                                    for p in tr.st["positions"]], "traded": tr.st["traded"]}
    if not GOLDEN.exists():                                        # first run writes the record from the pre-split code
        GOLDEN.parent.mkdir(exist_ok=True)
        GOLDEN.write_text(json.dumps(got, indent=1, default=str))
        pytest.skip("golden record written")
    want = json.loads(GOLDEN.read_text())
    assert json.loads(json.dumps(got, default=str)) == want
