import json

import numpy as np
import pandas as pd
import pytest
import yaml

from tradebot.config import load_rulebook
from tradebot.paper.run import ROOT
from tradebot.squeeze import rules as R
from tradebot.squeeze.run import Squeeze


@pytest.fixture(scope="module")
def cfg():
    return yaml.safe_load(open(ROOT / "config" / "squeeze.yaml"))


def runup(stall_days):
    """10 flat days at $10, a run to $35 (peak high $36 on day 13), then `stall_days` lower days."""
    c = [10.0] * 10 + [14, 22, 33, 35] + [32.0] * stall_days
    h = [10.2] * 10 + [15, 23, 34, 36] + [33.0] * stall_days
    v = [2e6] * len(c)
    return np.array(c), np.array(h), np.array(v)


def test_event_needs_double_then_counts_triple(cfg):
    c, h, v = runup(0)
    ev = R.events(c, v, cfg["find"])
    assert ev[0][0] == 11 and ev[0][1] == 10.0                  # first close at 2x the 10-day low ($22)
    assert ev[0][2] == pytest.approx(1.2)                         # +120% that day: below the +200% min_run


def test_stall_signal_after_three_days_without_new_high(cfg):
    s = cfg["stall"]
    for days, want in [(1, "stalling"), (2, "stalling"), (3, "signal"), (4, "entered")]:
        c, h, v = runup(days)
        st = R.stall_state(h, c, 11, 10.0, 1.2, 3, s)
        assert st["status"] == want, days
        assert st["peak"] == 36
    c, h, v = runup(2)
    assert R.stall_state(h, c, 11, 10.0, 1.2, 2, s)["status"] == "signal"


def test_new_high_restarts_the_count_and_giving_back_cancels(cfg):
    s = cfg["stall"]
    c, h, v = runup(2)
    c, h = np.append(c, 37.0), np.append(h, 38.0)                  # new high on the 3rd day
    assert R.stall_state(h, c, 11, 10.0, 1.2, 3, s)["status"] == "running"
    c, h, v = runup(1)
    c, h = np.append(c, 15.0), np.append(h, 20.0)                  # below base + half the gain (10 + 6)
    assert R.stall_state(h, c, 11, 10.0, 1.2, 3, s)["status"] == "gave back"


def test_stop_above_peak_capped_at_50pct(cfg):
    tr = cfg["trade"]
    assert R.stop_price(30.0, 36.0, tr) == pytest.approx(36.72)
    assert R.stop_price(20.0, 36.0, tr) == pytest.approx(30.0)
    assert R.borrow_cost(1000, 10, 100) == pytest.approx(27.78, abs=0.01)


class FakeAlpaca:
    def __init__(self, px):
        self.px, self.orders, self.n, self.now = px, {}, 0, pd.Timestamp.now(tz="UTC")

    def clock(self):
        return {"is_open": True}

    def latest(self, syms):
        t = pd.Timestamp.now(tz="UTC").isoformat()
        return ({s: {"bp": self.px[s] - 0.01, "ap": self.px[s] + 0.01, "t": t} for s in syms if s in self.px},
                {s: {"p": self.px[s], "t": t} for s in syms if s in self.px})

    def submit(self, **o):
        self.n += 1
        oid = f"o{self.n}"
        filled = o["type"] != "stop"
        price = float(o.get("limit_price") or self.px[o["symbol"]])
        self.orders[oid] = dict(id=oid, status="filled" if filled else "new", filled_qty=o["qty"] if filled else "0",
                                filled_avg_price=price if filled else None, filled_at=self.now.isoformat(), **o)
        return self.orders[oid]

    def wait_final(self, oid, s):
        return self.orders[oid]

    def order(self, oid):
        return self.orders[oid]

    def cancel(self, oid):
        if self.orders[oid]["status"] != "filled":
            self.orders[oid]["status"] = "canceled"

    def calendar(self, start, end):
        return [{"date": d.date().isoformat()} for d in pd.bdate_range(start, end)]

    def assets(self, status="active"):
        return [{"symbol": "RND", "tradable": True, "shortable": True, "easy_to_borrow": True, "exchange": "NYSE"}]

    def bars(self, syms, tf, start, end=None, feed="sip", adjustment="raw"):
        return pd.DataFrame([dict(symbol="RND", t=pd.Timestamp(end) - pd.Timedelta(days=1), o=20, h=21, l=19, c=20, v=1e6, vw=20)])


def scan_row(sym, **kw):
    r = dict(as_of_ny="", symbol=sym, event_date="2026-12-01", run_pct=250, base=10, peak=40.0, peak_date="2026-12-01",
             days_since_peak=3, last_close=30, last_date="2026-12-04", from_peak_pct=-25, kept_of_gain_pct=80, dollar_vol_m=20,
             status="signal", entry_date="2026-12-07", status_2day="entered", price_ok=True, shortable=True, easy_to_borrow=True, name="")
    r.update(kw)
    return r


def test_short_with_random_match_then_day10_cover(tmp_path, cfg):
    pcfg = yaml.safe_load(open(ROOT / "config" / "paper.yaml"))
    rules = load_rulebook()
    alp = FakeAlpaca({"SQZ": 30.0, "RND": 20.0, "HTB": 12.0, "TJX": 100.0})
    now = pd.Timestamp("2026-12-07 09:46", tz="America/New_York")
    alp.now = now
    sq = Squeeze(tmp_path, alp, cfg, pcfg, rules, now=now)
    pd.DataFrame([scan_row("SQZ"), scan_row("HTB", easy_to_borrow=False), scan_row("TJX")]).to_csv(sq.day_dir / "scan.csv", index=False)
    sq.run()
    pos = {p["sleeve"]: p for p in sq.st["positions"]}
    assert set(pos) == {"squeeze", "squeeze_random"}
    s = pos["squeeze"]
    assert s["qty"] == 8 and s["entry"] == pytest.approx(29.96, abs=0.01)    # 10% of $2,500 at the bid less 0.1%
    assert s["stop_price"] == pytest.approx(R.stop_price(s["entry"], 40.0, cfg["trade"]))
    assert s["exit_date"] == "2026-12-18"                                      # 10th trading day counting the entry day
    assert pos["squeeze_random"]["symbol"] == "RND" and pos["squeeze_random"]["exit_date"] == "2026-12-18"
    ev = [json.loads(x) for x in (sq.day_dir / "events.jsonl").read_text().splitlines()]
    whys = {e["symbol"]: e.get("why") for e in ev if e["kind"] == "signal"}
    assert whys["HTB"].startswith("hard to borrow") and whys["TJX"].startswith("excluded")
    sq.save()
    # day 10 at 15:46: both covered at the ask; P&L after fees and borrow
    alp.px.update(SQZ=24.0, RND=21.0)
    alp.now = pd.Timestamp("2026-12-18 15:46", tz="America/New_York")
    sq2 = Squeeze(tmp_path, alp, cfg, pcfg, rules, now=alp.now)
    sq2.run()
    t = sq2.trades.set_index("sleeve")
    assert len(sq2.st["positions"]) == 0
    assert t.loc["squeeze", "exit_reason"] == "day 10 exit" and t.loc["squeeze", "days_held"] == 12
    assert t.loc["squeeze", "gross_usd"] == pytest.approx((29.96 - 24.03) * 8, abs=0.05)
    assert t.loc["squeeze", "net_usd"] < t.loc["squeeze", "gross_usd"] and t.loc["squeeze", "borrow_usd"] > 0
    assert t.loc["squeeze_random", "net_usd"] < 0


def test_stop_fill_is_recorded(tmp_path, cfg):
    pcfg = yaml.safe_load(open(ROOT / "config" / "paper.yaml"))
    alp = FakeAlpaca({"SQZ": 30.0, "RND": 20.0})
    sq = Squeeze(tmp_path, alp, cfg, pcfg, load_rulebook(), now=pd.Timestamp("2026-12-07 09:46", tz="America/New_York"))
    pd.DataFrame([scan_row("SQZ")]).to_csv(sq.day_dir / "scan.csv", index=False)
    sq.run()
    p = next(p for p in sq.st["positions"] if p["sleeve"] == "squeeze")
    alp.orders[p["stop_order_id"]].update(status="filled", filled_qty=str(p["qty"]), filled_avg_price=p["stop_price"])
    sq2 = Squeeze(tmp_path, alp, cfg, pcfg, load_rulebook(), now=pd.Timestamp("2026-12-08 10:01", tz="America/New_York"))
    sq2.run()
    t = sq2.trades[sq2.trades["sleeve"] == "squeeze"].iloc[0]
    assert t["exit_reason"] == "stop" and t["net_usd"] < 0


def test_dashboard_reads_the_squeeze_test(tmp_path, cfg):
    from tradebot.dashboard.build import build
    pcfg = yaml.safe_load(open(ROOT / "config" / "paper.yaml"))
    alp = FakeAlpaca({"SQZ": 30.0, "RND": 20.0, "HTB": 12.0})
    alp.now = pd.Timestamp("2026-12-07 09:46", tz="America/New_York")
    sq = Squeeze(tmp_path, alp, cfg, pcfg, load_rulebook(), now=alp.now)
    pd.DataFrame([scan_row("SQZ"), scan_row("HTB", easy_to_borrow=False)]).to_csv(sq.day_dir / "scan.csv", index=False)
    sq.run()
    d = build(tmp_path, pcfg, load_rulebook(), live=False)["squeeze"]
    assert [r["s"] for r in d["scan"]["rows"]] == ["SQZ", "HTB"] and d["scan"]["rows"][1]["etb"] is False
    assert d["sleeves"]["squeeze"]["open"] == 1 and d["sleeves"]["squeeze_random"]["open"] == 1
    assert d["borrow"] == {"shorted": 1, "hard to borrow at Alpaca (paper can't short it)": 1}
    assert len(d["positions"]) == 2 and json.dumps(d)
