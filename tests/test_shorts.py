"""The short book paper runner: signals come from saved files, orders go through the squeeze runner's handling."""
import json

import pandas as pd
import pytest
import yaml

from test_squeeze import FakeAlpaca
from tradebot.config import load_rulebook
from tradebot.overseer import checks as C
from tradebot.pipeline import registry, setups
from tradebot.shorts import run as S

NY = "America/New_York"


class Alp(FakeAlpaca):
    def __init__(self, px, hard=()):
        super().__init__(px)
        self.hard = set(hard)

    def asset(self, sym):
        return {"symbol": sym, "shortable": True, "easy_to_borrow": sym not in self.hard}


@pytest.fixture
def cfgs():
    return yaml.safe_load(open("config/shorts.yaml")), yaml.safe_load(open("config/paper.yaml"))


def state(tmp_path, rows, ext=None):
    d = tmp_path / "autolab" / "signals"
    d.mkdir(parents=True)
    (d / "latest.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    if ext:
        (tmp_path / "shadow").mkdir()
        (tmp_path / "shadow" / "switch_extfade.json").write_text(json.dumps(ext))
    return tmp_path


def sig(sym, family="reverse_split_short", tier="small", date="2026-12-11", status="new signal", **k):
    return {"family": family, "tier": tier, "sym": sym, "side": -1, "signal_date": date, "price": 10.0, "status": status,
            "params": {"hold": 5}, **k}


def test_config_and_registry_agree():
    cfg = yaml.safe_load(open("config/shorts.yaml"))
    assert registry.may_trade(cfg["book"]["strategy"]) and registry.get(cfg["book"]["strategy"])["sleeve"] == cfg["book"]["sleeve"]
    assert cfg["book"]["sleeve"] in cfg["sleeves"] and cfg["trade"]["disaster_stop_pct"] == 100
    import sys
    sys.path.insert(0, "research/autolab")
    from families import FadeBook                                   # the parts and holds are the research rule's
    want = {(n, p["hold"]) for n, p in FadeBook.PARTS} | {("ext", 3)}
    got = {(p.get("family", "ext"), p["hold_days"]) for p in cfg["book"]["parts"]}
    assert got == want


def test_only_fresh_signals_of_the_books_parts_are_taken(tmp_path, cfgs):
    rows = [sig("AAA", borrow_fee_pct=2.0), sig("OLD", date="2026-12-10"), sig("OPEN", status="open"), sig("BIG", tier="main"),
            sig("DCT", family="deadcat_short"), sig("OTHER", family="gap_fail_short")]
    ext = {"for_session": "2026-12-14", "signal_date": "2026-12-11", "on": {"small": True, "main": False},
           "signals": [{"symbol": "EXT", "tier": "small", "pm_px": 4.0}, {"symbol": "SUS", "tier": "small", "suspect": True},
                       {"symbol": "AAA", "tier": "small"}, {"symbol": "MAIN", "tier": "main"}]}
    st = state(tmp_path, rows, ext)
    sb = S.ShortBook(st, Alp({}), *cfgs, load_rulebook(), now=pd.Timestamp("2026-12-14 09:31", tz=NY))
    got = sb.scan()
    assert list(got["symbol"]) == ["AAA", "DCT", "EXT"]
    assert list(got["hold_days"]) == [5, 10, 3] and list(got["part"]) == ["reverse_split_short", "deadcat_short", "ext_volume_gap_fade_short"]
    stale = dict(ext, for_session="2026-12-11")
    (st / "shadow" / "switch_extfade.json").write_text(json.dumps(stale))
    assert "EXT" not in set(sb.scan()["symbol"])


def test_short_then_cover_on_the_parts_last_day(tmp_path, cfgs):
    cfg, pcfg = cfgs
    st = state(tmp_path, [sig("AAA", borrow_fee_pct=20.0), sig("HTB"), sig("DEAR", borrow_fee_pct=400.0), sig("TJX")])
    alp = Alp({"AAA": 10.0, "HTB": 5.0, "DEAR": 5.0, "TJX": 100.0}, hard={"HTB"})
    now = pd.Timestamp("2026-12-14 09:46", tz=NY)
    alp.now = now.tz_convert("UTC")
    sb = S.ShortBook(st, alp, cfg, pcfg, load_rulebook(), now=now)
    sb.run()
    [p] = sb.st["positions"]
    # 5% of $2,500 = $125 at the $9.99 bid less the limit buffer = 12 shares; cover on trading day 5; stop at double
    assert (p["symbol"], p["qty"], p["sleeve"], p["exit_date"], p["part"]) == ("AAA", 12, "fade_book", "2026-12-18", "reverse_split_short")
    assert p["stop_price"] == round(p["entry"] * 2, 2) and p["stop_order_id"] and p["borrow_rate_pct_year"] == 20.0
    ev = [json.loads(x) for x in (st / "shorts" / "days" / "2026-12-14" / "events.jsonl").read_text().splitlines()]
    why = {e["symbol"]: e["why"] for e in ev if e["kind"] == "signal"}
    assert why["AAA"] is None and why["HTB"].startswith("hard to borrow") and why["DEAR"].startswith("IBKR borrow fee 400%")
    assert why["TJX"] == "excluded symbol (TJX)"
    made = setups.read(st / "days" / "2026-12-14")
    assert {s["symbol"] for s in made} == {"AAA", "HTB", "DEAR", "TJX"} and made[0]["strategy"] == "smallcap_fade_short_book" and made[0]["ladder"] == "paper"
    assert C.expected_positions([], sb.st["positions"]) == {"AAA": -12}              # what the overseer will expect at the broker

    again = S.ShortBook(st, alp, cfg, pcfg, load_rulebook(), now=now + pd.Timedelta(minutes=15))
    again.run()
    assert len(again.st["positions"]) == 1                                           # nothing is tried twice in a day

    last = pd.Timestamp("2026-12-18 15:46", tz=NY)
    alp.now = last.tz_convert("UTC")
    alp.px["AAA"] = 9.0
    sb2 = S.ShortBook(st, alp, cfg, pcfg, load_rulebook(), now=last)
    sb2.run()
    assert sb2.st["positions"] == []
    t = pd.read_csv(st / "shorts" / "trades.csv").iloc[-1]
    assert (t["exit_reason"], t["days_held"], t["part"], t["signal_date"]) == ("day 5 exit", 5, "reverse_split_short", "2026-12-11")
    assert t["gross_usd"] > 10 and t["borrow_usd"] == round(p["entry"] * 12 * 0.20 * 5 / 365, 2) and t["net_usd"] < t["gross_usd"]
    fills = pd.read_csv(st / "fills.csv")
    assert set(fills["strategy"]) == {"smallcap_fade_short_book"} and list(fills["side"]) == ["short", "cover"]


def test_limits_max_open_late_entries_and_the_ladder(tmp_path, cfgs, monkeypatch):
    cfg, pcfg = cfgs
    st = state(tmp_path, [sig(s) for s in ("A", "B", "C", "D")])
    alp = Alp({s: 10.0 for s in "ABCD"})
    late = S.ShortBook(st, alp, cfg, pcfg, load_rulebook(), now=pd.Timestamp("2026-12-14 11:01", tz=NY))
    late.run()
    assert late.st["positions"] == []                                                # research enters at the open; an hour on is too late
    now = pd.Timestamp("2026-12-14 09:31", tz=NY)
    alp.now = now.tz_convert("UTC")
    sb = S.ShortBook(st, alp, cfg, pcfg, load_rulebook(), now=now)
    sb.run()
    assert [p["symbol"] for p in sb.st["positions"]] == ["A", "B", "C"]              # max_open 3
    monkeypatch.setattr(registry, "may_trade", lambda name: False)
    st2 = state(tmp_path / "x", [sig("A")])
    off = S.ShortBook(st2, alp, cfg, pcfg, load_rulebook(), now=now)
    off.run()
    assert off.st["positions"] == []
    (st / "control").mkdir(exist_ok=True)


def test_dry_run_places_nothing(tmp_path, cfgs):
    st = state(tmp_path, [sig("A")])
    alp = Alp({"A": 10.0})
    sb = S.ShortBook(st, alp, *cfgs, load_rulebook(), dry_run=True, now=pd.Timestamp("2026-12-14 09:31", tz=NY))
    sb.run()
    assert alp.orders == {} and sb.st["positions"] == []


class SlowAlp(Alp):
    """Market orders are still "new" when first polled and fill (or cancel) only later, as at the open on 14 Dec 2026."""
    def __init__(self, px, late_fill=True):
        super().__init__(px)
        self.late_fill, self.polls, self.cancelled = late_fill, {}, []

    def latest(self, syms):
        return {}, {s: {"p": self.px[s]} for s in syms if s in self.px}          # no usable quote: straight to a market order

    def submit(self, **o):
        r = super().submit(**o)
        if o["type"] == "market":
            r.update(status="new", filled_qty="0", filled_avg_price=None)
        return r

    def cancel(self, oid):
        self.cancelled.append(oid)
        o = self.orders[oid]
        if o["type"] == "market" and o["status"] == "new":
            if self.late_fill:                                                  # the fill beat the cancel
                o.update(status="filled", filled_qty=o["qty"], filled_avg_price=self.px[o["symbol"]])
            else:
                o["status"] = "canceled"
        else:
            super().cancel(oid)


def test_a_market_order_that_fills_late_is_never_left_unrecorded(tmp_path, cfgs):
    now = pd.Timestamp("2026-12-14 09:32", tz=NY)
    st = state(tmp_path, [sig("AAA")])
    alp = SlowAlp({"AAA": 10.0})
    alp.now = now.tz_convert("UTC")
    sb = S.ShortBook(st, alp, *cfgs, load_rulebook(), now=now)
    sb.run()
    [p] = sb.st["positions"]                                                    # the late fill is in the records, with its stop
    assert (p["symbol"], p["qty"], p["entry"]) == ("AAA", 12, 10.0) and p["stop_order_id"]
    assert C.expected_positions([], sb.st["positions"]) == {"AAA": -12}

    st2 = state(tmp_path / "b", [sig("AAA")])
    alp2 = SlowAlp({"AAA": 10.0}, late_fill=False)
    sb2 = S.ShortBook(st2, alp2, *cfgs, load_rulebook(), now=now)
    sb2.run()
    assert sb2.st["positions"] == [] and len(alp2.cancelled) == 1               # no fill: the order is cancelled, not left live
    assert [o["status"] for o in alp2.orders.values()] == ["canceled"]
