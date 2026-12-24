"""Order-flow recorder: watchlist ranking, hot-set hysteresis, parquet store, recorder wiring with a fake IB."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from tradebot.orderflow import watchlist as wl
from tradebot.orderflow.recorder import Recorder, load_config, session_window

pa = pytest.importorskip("pyarrow")
ib_async = pytest.importorskip("ib_async")
import pyarrow.parquet as pq  # noqa: E402

from tradebot.orderflow.store import Store, compact  # noqa: E402
from tradebot.orderflow import backup  # noqa: E402


# --- watchlist -------------------------------------------------------------------------------------------------

def test_sources_and_rank():
    pm = {"complete": True, "gaps": [
        {"symbol": "AAA", "price_0900": 5, "gap": 0.4, "pm_dollar_volume": 9e6, "security_type": "CS"},
        {"symbol": "BBB", "price_0900": 0.5, "gap": 1.0, "pm_dollar_volume": 2e7},           # under $1
        {"symbol": "ETFX", "price_0900": 30, "gap": 0.2, "pm_dollar_volume": 5e7, "security_type": "ETF"},
        {"symbol": "TJX", "price_0900": 100, "gap": 0.1, "pm_dollar_volume": 1e8}]}
    gaps = wl.from_premarket(pm)
    assert [g[0] for g in gaps] == ["TJX", "AAA"]
    sigs = [{"id": 5, "ticker": "CCC", "label": "fda", "weight": 3, "last_close": 4},
            {"id": 6, "ticker": "DDD", "label": "news roundup", "weight": 0},
            {"id": 7, "ticker": "AAA", "label": "offering", "weight": 1, "last_close": 4},
            {"id": 8, "ticker": "EEE", "label": "news", "repeat": True}]
    news = wl.from_signals(sigs)
    assert [n[0] for n in news] == ["CCC", "AAA"] and "#5" in news[0][2]
    sw = {"for_session": "2026-12-08", "candidates": [{"symbol": "FFF", "strategy": "x", "side": "buy"}],
          "near_close": {"GGG": 3.1}}
    assert [s[0] for s in wl.from_switcher(sw, "2026-12-08")] == ["FFF", "GGG"]
    assert wl.from_switcher(sw, "2026-12-09") == []
    ranked = wl.rank({"gap": gaps, "news": news, "switcher": wl.from_switcher(sw, "2026-12-08")}, cap=5,
                     core=["SPY"], excluded=["TJX"])
    syms = [e.symbol for e in ranked]
    assert syms[0] == "SPY" and "TJX" not in syms and len(syms) == 5
    assert syms[1] == "AAA"                       # gap + news beats one source


def test_symbol_cleaning():
    assert wl._sym("brk.b") == "BRK B"
    assert wl._sym("") is None and wl._sym(None) is None and wl._sym("A$B") is None


def test_pick_hot_hysteresis():
    now = 10_000.0
    # empty start: top three by score
    assert wl.pick_hot({"A": 5, "B": 4, "C": 3, "D": 1}, {}, 3, now, 600, 1.5) == ["A", "B", "C"]
    cur = {"A": now - 60, "B": now - 60, "C": now - 60}
    # incumbents younger than min hold keep their slots even against a strong challenger
    assert set(wl.pick_hot({"A": 1, "B": 1, "C": 1, "D": 99}, cur, 3, now, 600, 1.5)) == {"A", "B", "C"}
    old = {k: now - 3600 for k in cur}
    # a challenger needs 1.5x the weakest
    assert set(wl.pick_hot({"A": 5, "B": 4, "C": 3, "D": 4}, old, 3, now, 600, 1.5)) == {"A", "B", "C"}
    assert set(wl.pick_hot({"A": 5, "B": 4, "C": 3, "D": 5}, old, 3, now, 600, 1.5)) == {"A", "B", "D"}
    assert wl.hot_score(0, 50) == 0 and wl.hot_score(1e6, 50) > wl.hot_score(1e6, 5)


def test_session_window_skips_holidays_and_weekends():
    cfg = load_config()
    assert session_window("2026-12-25", cfg) is None
    assert session_window("2026-12-12", cfg) is None
    s, e = session_window("2026-12-08", cfg)
    assert e - s == 16 * 3600


# --- store -----------------------------------------------------------------------------------------------------

def test_store_flush_and_compact(tmp_path):
    st = Store(tmp_path, "2026-12-08")
    st.add("l1", (2, "AAA", 1.0, 100.0, 1.1, 200.0, 1.05, 10.0, 1000.0, 1.2, 0.9, 1.0, 0.0, None, 1))
    st.add("l1", (1, "AAA", 1.0, 100.0, 1.1, 200.0, None, None, 900.0, 1.2, 0.9, 1.0, 0.0, 5e5, 1))
    st.event(3, "AAA", "halt", "T1", {"reason": "news pending"})
    with pytest.raises(ValueError):
        st.add("depth", (1, "AAA"))
    assert st.flush() == {"l1": 2, "events": 1}
    st.add("l1", (0, "BBB", None, None, None, None, None, None, None, None, None, None, None, None, 3))
    st.flush()
    # a restart continues the part numbering instead of overwriting
    assert Store(tmp_path, "2026-12-08")._seq == 2
    rows = compact(tmp_path / "2026-12-08")
    assert rows == {"l1": 3, "events": 1}
    t = pq.read_table(tmp_path / "2026-12-08" / "l1.parquet")
    assert t.column("ts").to_pylist() == [0, 1, 2]
    assert not (tmp_path / "2026-12-08" / "l1").exists()
    # parts written after a compaction are merged in on the next one
    st2 = Store(tmp_path, "2026-12-08")
    st2.event(9, None, "session_end")
    st2.flush()
    assert compact(tmp_path / "2026-12-08")["events"] == 2


class FakeS3:
    def __init__(self):
        self.objs = {}

    def head_object(self, Bucket, Key):
        if Key not in self.objs:
            raise KeyError(Key)
        return {"ContentLength": self.objs[Key]}

    def upload_file(self, path, bucket, key):
        import os
        self.objs[key] = os.path.getsize(path)


def test_backup_uploads_and_prunes(tmp_path):
    for day in ("2026-11-01", "2026-12-07", "2026-12-08"):
        st = Store(tmp_path, day)
        st.event(1, None, "session_start")
        st.flush()
    s3 = FakeS3()
    rep = backup.run(tmp_path, "2026-12-08", retention_days=21, s3=s3, bucket="b")
    assert "2026-12-08" not in rep["days"]                      # today is left alone
    assert rep["days"]["2026-11-01"].get("pruned") and not (tmp_path / "2026-11-01").exists()
    assert (tmp_path / "2026-12-07" / "events.parquet").exists()
    assert "orderflow/2026-12-07/events.parquet" in s3.objs
    # today's day is backed up once its session has ended (summary.json written)
    (tmp_path / "2026-12-08" / "summary.json").write_text("{}")
    rep = backup.run(tmp_path, "2026-12-08", retention_days=21, s3=s3, bucket="b")
    assert "2026-12-08" in rep["days"] and "orderflow/2026-12-08/summary.json" in s3.objs
    # without R2 nothing is deleted
    rep = backup.run(tmp_path, "2026-12-30", retention_days=1, s3=None)
    assert (tmp_path / "2026-12-07").exists() and rep["r2"] is False


# --- recorder with a fake IB -----------------------------------------------------------------------------------

class Ev:
    def __init__(self):
        self.h = []

    def __iadd__(self, f):
        self.h.append(f)
        return self

    def emit(self, *a):
        for f in self.h:
            f(*a)


class FakeIB:
    def __init__(self, accounts=("DU123",)):
        self.connected = False
        self.accounts = list(accounts)
        self.calls = []
        self.pendingTickersEvent, self.errorEvent, self.disconnectedEvent = Ev(), Ev(), Ev()

    def isConnected(self):
        return self.connected

    def connect(self, host, port, clientId, readonly, timeout):
        assert readonly is True
        self.calls.append(("connect", port, clientId))
        self.connected = True

    def disconnect(self):
        self.connected = False

    def managedAccounts(self):
        return self.accounts

    def reqMarketDataType(self, t):
        self.calls.append(("mdt", t))

    def reqScannerData(self, sub):
        c = SimpleNamespace(symbol="SCN")
        return [SimpleNamespace(rank=0, contractDetails=SimpleNamespace(contract=c))]

    def qualifyContracts(self, *cs):
        for c in cs:
            c.conId = abs(hash(c.symbol)) % 10**6 + 1
        return list(cs)

    def reqContractDetails(self, c):
        names = {"AVXX": ("ETF", "Defiance Daily Target 2x Long AVAV ETF"), "TQQQ": ("ETF", "ProShares UltraPro QQQ"),
                 "LEVX": (None, "T-Rex 2X Inverse MSTR Daily Target ETF")}
        t, n = names.get(c.symbol, ("COMMON", c.symbol + " Inc"))
        return [SimpleNamespace(stockType=t, longName=n)]

    def reqMktData(self, c, ticks=""):
        self.calls.append(("mkt", c.symbol))
        return ib_async.Ticker(contract=c)

    def cancelMktData(self, c):
        self.calls.append(("cancel_mkt", c.symbol))

    def reqMktDepth(self, c, numRows, isSmartDepth):
        self.calls.append(("depth", c.symbol))
        self.depth_log = getattr(self, "depth_log", []) + [("req", c.symbol, c.exchange, isSmartDepth)]

    def cancelMktDepth(self, c, isSmartDepth):
        self.calls.append(("cancel_depth", c.symbol))
        self.depth_log = getattr(self, "depth_log", []) + [("cancel", c.symbol, c.exchange, isSmartDepth)]

    def reqTickByTickData(self, c, kind, n, ignore):
        self.calls.append(("tbt", c.symbol, kind))

    def cancelTickByTickData(self, c, kind):
        self.calls.append(("cancel_tbt", c.symbol, kind))

    def sleep(self, s):
        pass

    # order methods must never be touched
    def placeOrder(self, *a):
        raise AssertionError("the recorder must never place orders")


def test_recorder_refuses_live(tmp_path):
    with pytest.raises(RuntimeError):
        Recorder(FakeIB(), tmp_path, port=4001)
    rec = Recorder(FakeIB(accounts=["U999"]), tmp_path, port=4002)
    with pytest.raises(RuntimeError):
        rec.connect()


def test_recorder_day(tmp_path, monkeypatch):
    cfg = load_config()
    cfg["lines"] = 6
    t = [1_000_000.0]
    ib = FakeIB()
    rec = Recorder(ib, tmp_path, cfg, crawler=None, port=4002, delayed=True, clock=lambda: t[0])
    monkeypatch.setattr(wl, "read_switcher", lambda *a, **k: {
        "for_session": "2026-12-08", "candidates": [{"symbol": s, "strategy": "x", "side": "buy"}
                                                     for s in ("AAA", "BBB", "CCC", "DDD", "TJX")]})
    rec.connect()
    assert ("mdt", 3) in ib.calls
    rec.day = "2026-12-08"
    rec.store = Store(tmp_path, rec.day)
    rec.rebuild()
    assert set(rec.tickers) == {"SPY", "QQQ", "IWM", "AAA", "SCN", "BBB"}       # cap 6, core first, no TJX
    wl_file = json.loads((tmp_path / "2026-12-08" / "watchlist.json").read_text())
    assert {n["symbol"] for n in wl_file["names"][:3]} == {"SPY", "QQQ", "IWM"}

    # live activity picks the hot names: AAA busiest, then SCN, then BBB
    for s, vol, last, close in (("AAA", 5e5, 6.0, 4.0), ("SCN", 2e5, 3.0, 2.9), ("BBB", 1e4, 10.0, 10.0),
                                ("SPY", 9e7, 600.0, 600.0)):
        tk = rec.tickers[s]
        tk.volume, tk.last, tk.close = vol, last, close
    rec.rerank()
    assert rec.hot_order == ["AAA", "SCN", "BBB"]
    kinds = [c for c in ib.calls if c[0] in ("depth", "tbt")]
    assert ("depth", "AAA") in kinds and ("tbt", "AAA", "BidAsk") in kinds and ("tbt", "BBB", "BidAsk") not in kinds
    assert len([c for c in kinds if c[0] == "depth"]) == 3
    assert len([c for c in kinds if c[0] == "tbt"]) == 5

    # incoming data lands in the right streams
    tk = rec.tickers["AAA"]
    tk.ticks = [object()]
    tk.bid, tk.ask, tk.halted = 5.9, 6.1, 1.0
    tk.tickByTicks = [ib_async.TickByTickAllLast(1, datetime(2026, 12, 8, 15, tzinfo=timezone.utc), 6.0, 100,
                                                 ib_async.TickAttribLast(False, True), "NSDQ", "@"),
                      ib_async.TickByTickBidAsk(datetime(2026, 12, 8, 15, tzinfo=timezone.utc), 5.9, 6.1, 300, 200,
                                                ib_async.TickAttribBidAsk())]
    tk.domTicks = [ib_async.MktDepthData(datetime(2026, 12, 8, 15, tzinfo=timezone.utc), 0, "NSDQ", 0, 1, 5.9, 300)]
    rec.on_tickers([tk])
    assert {k: len(v) for k, v in rec.store.buf.items() if v and k != "events"} == \
        {"l1": 1, "trades": 1, "quotes": 1, "depth": 1}
    assert rec.store.buf["trades"][0][7] is False and rec.store.buf["trades"][0][8] is True
    assert any(e[2] == "ibkr_halted" for e in rec.store.buf["events"])

    # a data-permission error marks the name and it leaves the hot set at the next re-rank
    rec.on_error(-1, 162, "Historical Market Data Service error message:API scanner subscription cancelled: 5")
    assert not any(e["code"] == 162 for e in rec.errors)
    rec.on_error(1, 10092, "Deep market data is not supported", rec.contracts["SCN"])
    assert "SCN" in rec.no_data
    t[0] += 3600
    rec.rerank()
    assert "SCN" not in rec.hot_order
    rec.rebuild()
    assert "SCN" in rec.tickers           # still streaming Level 1: only the hot set excludes it
    rec.status("recording")
    assert json.loads((tmp_path / "status.json").read_text())["streaming"] == 6

    # a competing live session kills the feed: after 5 quiet minutes every stream is re-requested
    rec.on_error(-1, 10197, "No market data during competing live session", rec.contracts["AAA"])
    assert rec.status("recording")["competing_session"] is True
    hot_before = list(rec.hot_order)
    rec.last_tick = t[0]                  # last update just now
    assert not rec.stale()
    t[0] += 301
    assert rec.stale()
    n_mkt = len([c for c in ib.calls if c[0] == "mkt"])
    rec.resubscribe()
    assert len([c for c in ib.calls if c[0] == "mkt"]) == n_mkt + 6 and len(rec.tickers) == 6
    assert rec.hot_order == hot_before and not rec.stale()
    assert any(e[2] == "resubscribe" for e in rec.store.buf["events"])

    rec.end_day()
    assert rec.tickers == {} and (tmp_path / "2026-12-08" / "l1.parquet").exists()
    summary = json.loads((tmp_path / "2026-12-08" / "summary.json").read_text())
    assert summary["rows"]["depth"] == 1 and summary["delayed"] is True


class FakeCrawler:
    configured = True

    def __init__(self):
        self.calls = []
        self.pm = {"0900": {"complete": False, "gaps": []},
                   "0800": {"complete": True, "partial": True, "gaps": [
                       {"symbol": "EARLY", "price_0800": 4.0, "gap": 0.3, "pm_dollar_volume": 3e6}]}}
        self.halt_pages = [
            {"halts": [{"id": 10, "ticker": "HLT", "halt_code": "T1", "halted_at": "2026-12-08T14:39:57.280Z",
                        "resumed_at": None}], "next_after": 10, "more": False},
            {"halts": [{"id": 10, "ticker": "HLT", "halt_code": "T1", "halted_at": "2026-12-08T14:39:57.280Z",
                        "resumed_at": "2026-12-08T15:10:00.000Z", "resume_id": 12}], "next_after": 12, "more": False},
        ]

    def get(self, path, **p):
        self.calls.append((path, p))
        if path == "/api/bot/premarket":
            return self.pm[p["snapshot"]]
        if path == "/api/bot/halts":
            return self.halt_pages.pop(0) if self.halt_pages else {"halts": [], "next_after": p.get("after"), "more": False}
        return {"items": []}

    def signals(self, after, **k):
        return [], after, False

    def watchlist(self, day):
        return {"items": []}


def test_crawler_premarket_snapshots_and_incremental_halts(tmp_path):
    cr = FakeCrawler()
    src, info = wl.crawler_sources(cr, "2026-12-09", "2026-12-08T00:00:00Z")
    assert [g[0] for g in src["gap"]] == ["EARLY"] and info["premarket_snapshot"] == "0800"
    cr.pm["0900"] = {"complete": True, "partial": False, "gaps": [
        {"symbol": "LATE", "price_0900": 5.0, "gap": 0.5, "pm_dollar_volume": 9e6}]}
    src, info = wl.crawler_sources(cr, "2026-12-09", "2026-12-08T00:00:00Z")
    assert [g[0] for g in src["gap"]] == ["LATE"] and info["premarket_snapshot"] == "0900"

    rec = Recorder(FakeIB(), tmp_path, load_config(), crawler=cr, port=4002)
    rec.day = "2026-12-08"
    rec.store = Store(tmp_path, rec.day)
    rec.poll_crawler()                        # first call: since= start of session
    rec.poll_crawler()                        # then after=; the same halt returns with its resume
    rec.poll_crawler()                        # nothing new: no duplicate events
    halts = [c for c in cr.calls if c[0] == "/api/bot/halts"]
    assert "since" in halts[0][1] and halts[0][1]["since"].startswith("2026-12-08T09:00")
    assert halts[1][1]["after"] == 10 and halts[2][1]["after"] == 12
    ev = [(e[2], e[1]) for e in rec.store.buf["events"]]
    assert ev == [("halt", "HLT"), ("resume", "HLT")]
    want = int(datetime(2026, 12, 8, 14, 39, 57, 280000, tzinfo=timezone.utc).timestamp() * 1e9)
    assert abs(rec.store.buf["events"][0][0] - want) < 1000                # millisecond halt time kept


def test_depth_moves_to_nasdaq_direct_on_2152(tmp_path):
    """IEX-only SMART depth (warning 2152 naming NASDAQ) -> that name's book comes straight from NASDAQ (TotalView);
    if NASDAQ refuses too, back to SMART once, with no ping-pong."""
    cfg = load_config()
    ib = FakeIB()
    rec = Recorder(ib, tmp_path, cfg, crawler=None, port=4002, clock=lambda: 1_000_000.0)
    rec.connect()
    rec.day = "2026-12-09"
    rec.store = Store(tmp_path, rec.day)
    rec.watch(["AAA", "BBB"])
    rec.set_hot(["AAA", "BBB"])
    assert ("req", "AAA", "SMART", True) in ib.depth_log
    msg = ("Exchanges - Depth: IEX; Top: BYX; Need additional market data permissions - Depth: NASDAQ; BATS; ARCA; "
           "Unknown market data permissions - Top: PEARL;")
    rec.on_error(5, 2152, msg, rec.contracts["AAA"])
    assert rec.depth_direct == {"AAA"}
    assert ib.depth_log[-2:] == [("cancel", "AAA", "SMART", True), ("req", "AAA", "NASDAQ", False)]
    assert rec.contracts["AAA"].exchange == "SMART"        # Level 1 contract untouched
    rec.on_error(6, 2152, "Need additional market data permissions - Depth: BATS; ARCA; ", rec.contracts["BBB"])
    assert "BBB" not in rec.depth_direct                    # NASDAQ not missing: nothing to gain
    rec.on_error(7, 10092, "Deep market data is not supported for this combination", rec.contracts["AAA"])
    assert rec.depth_direct == set() and ib.depth_log[-1] == ("req", "AAA", "SMART", True)
    n = len(ib.depth_log)
    rec.on_error(8, 2152, msg, rec.contracts["AAA"])
    assert len(ib.depth_log) == n                           # refused once: stays on SMART
    rec.retry_depth()                                       # hourly: tries NASDAQ again (an add-on may be live now)
    assert rec.depth_direct == {"AAA"} and ib.depth_log[-1] == ("req", "AAA", "NASDAQ", False)
    rec.set_hot([])
    assert rec.status("recording")["depth_direct"] == ["AAA"]   # remembered for its next hot spell


def test_depth_cap_learned_from_309(tmp_path):
    cfg = load_config()
    cfg["hot"]["depth"] = 6
    ib = FakeIB()
    rec = Recorder(ib, tmp_path, cfg, crawler=None, port=4002, clock=lambda: 1_000_000.0)
    rec.connect()
    rec.day = "2026-12-09"
    rec.store = Store(tmp_path, rec.day)
    rec.watch(["A1", "A2", "A3", "A4", "A5", "A6"])
    rec.set_hot(["A1", "A2", "A3", "A4", "A5", "A6"])
    assert len([c for c in ib.calls if c[0] == "depth"]) == 6
    rec.on_error(9, 309, "Max number (3) of market depth requests has been reached", rec.contracts["A4"])
    assert rec.cfg["hot"]["depth"] == 3 and rec.status("recording")["depth_slots"] == 3


def test_line_refused_101_is_retried(tmp_path):
    cfg = load_config()
    ib = FakeIB()
    now = [1_000_000.0]
    rec = Recorder(ib, tmp_path, cfg, crawler=None, port=4002, clock=lambda: now[0])
    rec.connect()
    rec.day = "2026-12-09"
    rec.store = Store(tmp_path, rec.day)
    rec.watch(["L1", "L2"])
    assert "L2" in rec.tickers
    rec.on_error(12, 101, "Max number of tickers has been reached", rec.contracts["L2"])
    assert "L2" not in rec.tickers and rec.status("recording")["line_refused"] == ["L2"]
    assert rec.line_cap == len(rec.tickers)      # cap learned: watch() stops asking for more lines
    rec.watch(["L3"])
    assert "L3" not in rec.tickers
    rec.retry_lines()                      # too soon: waits 15 minutes
    assert "L2" not in rec.tickers
    now[0] += 901
    rec.retry_lines()                      # probe: the cap rises by two and the refused name is asked again
    assert "L2" in rec.tickers and rec.line_refused == {} and rec.line_cap == len(rec.tickers) + 1
    rec.on_error(13, 101, "Max number of tickers has been reached", rec.contracts["L2"])
    assert rec.status("recording")["line_cap"] == len(rec.tickers)
    # nothing refused is left to probe (a rebuild pruned it): the cap still creeps back up, it never sticks low
    rec.line_refused.clear()
    low = rec.line_cap
    now[0] += 901
    rec.retry_lines()
    assert rec.line_cap == low + 2 and "rebuild" not in rec.timers
    rec.watch(["L3"])
    assert "L3" in rec.tickers


def test_etps_filtered_and_catalyst_boost(tmp_path):
    cfg = load_config()
    ib = FakeIB()
    rec = Recorder(ib, tmp_path, cfg, crawler=None, port=4002, clock=lambda: 1_000_000.0)
    rec.connect()
    rec.day = "2026-12-09"
    rec.store = Store(tmp_path, rec.day)
    rec.watch(["SPY", "AVXX", "TQQQ", "LEVX", "NEWS", "PLAIN"])
    assert set(rec.tickers) == {"SPY", "NEWS", "PLAIN"}          # ETPs skipped, core index ETF kept
    assert rec.kind["AVXX"]["underlying"] == "AVAV" and rec.kind["LEVX"]["lev"] == "2x short"
    rec.reasons["NEWS"] = ["news earnings #1"]
    rec.reasons["PLAIN"] = ["scanner TOP_PERC_GAIN #1"]
    for s, vol in (("NEWS", 100_000), ("PLAIN", 120_000)):
        t = rec.tickers[s]
        t.volume, t.last, t.close = vol, 10.0, 9.0
    rec.cfg["hot"]["depth"] = rec.cfg["hot"]["tbt_last"] = 1
    rec.rerank()
    assert rec.hot_order == ["NEWS"]      # slightly less active, but the catalyst boost wins the single slot


def test_depth_venues_from_2152(tmp_path):
    cfg = load_config()
    ib = FakeIB()
    rec = Recorder(ib, tmp_path, cfg, crawler=None, port=4002, clock=lambda: 1_000_000.0)
    rec.connect()
    rec.day = "2026-12-09"
    rec.store = Store(tmp_path, rec.day)
    rec.watch(["MOD"])
    rec.set_hot(["MOD"])
    rec.on_error(5, 2152, "Exchanges - Depth: NASDAQ; IEX; Top: BYX; AMEX; Need additional market data permissions - "
                          "Depth: BATS; ARCA; BEX; ", rec.contracts["MOD"])
    assert rec.status("recording")["depth_venues"] == {"MOD": ["NASDAQ", "IEX"]}
    rec.on_error(6, 2152, "Exchanges - Depth: NASDAQ; IEX; Need additional market data permissions - Depth: BATS; "
                          "ARCA; BEX; NYSE; Unknown market data permissions - Top: X;", rec.contracts["MOD"])
    assert rec.status("recording")["depth_venues"] == {"MOD": ["NASDAQ", "IEX"]}


def test_pick_strata_one_slot_per_situation():
    strata = list(wl.STRATA)
    tag = {"NEWS": {"news"}, "GAP": {"gap", "scanner"}, "MOVE": {"scanner"}, "MOVE2": {"scanner"}, "SW": {"switcher"},
           "HALT": {"halt"}}
    sc = {"NEWS": 5.0, "GAP": 9.0, "MOVE": 20.0, "MOVE2": 3.0, "SW": 12.0, "HALT": 0.0}
    now = 10_000.0
    got = wl.pick_strata(sc, {}, {}, strata, tag, {}, now, 900, 1.5)
    assert got == [("GAP", 0, "catalyst"), ("MOVE", 1, "nonews"), ("SW", 2, "flex:switcher")]
    cur = {s: now - 60 for s, _, _ in got}
    slot = {s: i for s, i, _ in got}
    # a fresh halt does not break the minimum hold, but takes the flex slot once the hold is over
    assert [s for s, *_ in wl.pick_strata(sc, cur, slot, strata, tag, {"HALT": now - 30}, now, 900, 1.5)] == \
        ["GAP", "MOVE", "SW"]
    old = {s: now - 2000 for s in cur}
    got = wl.pick_strata(sc, old, slot, strata, tag, {"HALT": now - 30}, now, 900, 1.5)
    assert got == [("GAP", 0, None), ("MOVE", 1, None), ("HALT", 2, "flex:halt")]
    # challengers only compete inside their own situation: a huge no-news mover cannot take the catalyst slot
    sc2 = dict(sc, MOVE2=500.0, NEWS=10.0)
    got = wl.pick_strata(sc2, old, slot, strata, tag, {}, now, 900, 1.5)
    assert got[0] == ("GAP", 0, None) and got[1] == ("MOVE2", 1, "nonews")
    # no news or gap name at all: the slot is filled by the most active free name and labelled "fill"
    plain = {"MOVE": {"scanner"}, "MOVE2": {"scanner"}}
    got = wl.pick_strata({"MOVE": 4.0, "MOVE2": 3.0}, {}, {}, strata, plain, {}, now, 900, 1.5)
    assert got == [("MOVE", 0, "fill"), ("MOVE2", 1, "nonews")]


def test_hot_selection_is_frozen():
    """The hot-slot rule and its settings are frozen under a label. If this fails you changed the rule or the hot
    block of config/orderflow.yaml: give hot.selection a new label, describe the change in docs/orderflow.md
    ("Hot-slot design"), tell the research loop, and add the new label and hash here."""
    import hashlib
    import inspect
    h = load_config()["hot"]
    blob = json.dumps({k: h[k] for k in sorted(h) if k != "selection"}, sort_keys=True) + \
        inspect.getsource(wl.pick_strata) + inspect.getsource(wl.tags) + inspect.getsource(wl.hot_score)
    digest = hashlib.sha1(blob.encode()).hexdigest()[:12]
    frozen = {"2026-12-11.strata3": "867111de9ed2"}
    assert frozen.get(h["selection"]) == digest, f"hot-slot rule changed: new label needed (hash now {digest})"


def test_halt_takes_flex_slot_and_rows_are_stamped(tmp_path):
    cfg = load_config()
    ib = FakeIB()
    now = [1_000_000.0]
    rec = Recorder(ib, tmp_path, cfg, crawler=None, port=4002, clock=lambda: now[0])
    rec.connect()
    rec.day = "2026-12-11"
    rec.store = Store(tmp_path, rec.day)
    rec.watch(["NEWS", "PLAIN", "OTHER", "HLT"])
    rec.reasons.update(NEWS=["news earnings #1"], PLAIN=["scanner HOT_BY_VOLUME #1"], OTHER=["scanner HOT_BY_VOLUME #2"],
                       HLT=["scanner TOP_PERC_GAIN #3"])
    for s, vol in (("NEWS", 100_000), ("PLAIN", 120_000), ("OTHER", 90_000), ("HLT", 10)):
        t = rec.tickers[s]
        t.volume, t.last, t.close = vol, 10.0, 9.0
    rec.rerank()
    assert rec.hot_label == {"NEWS": "catalyst", "PLAIN": "nonews", "OTHER": "flex"}
    on = [e for e in rec.store.buf["events"] if e[2] == "hot_on"]
    assert {e[3] for e in on} == {"catalyst", "nonews", "flex"}
    assert all(json.loads(e[4])["sel"] == cfg["hot"]["selection"] for e in on)
    rec.halt_at["HLT"] = now[0] + 1000
    now[0] += 1200
    rec.rerank()
    assert rec.hot_label["HLT"] == "flex:halt" and "OTHER" not in rec.hot
    st = rec.status("recording")
    assert st["selection"] == cfg["hot"]["selection"] and st["hot_slots"]["HLT"] == "flex:halt"


def test_status_carries_server_page_detail(tmp_path):
    cfg = load_config()
    ib = FakeIB()
    now = [1_000_000.0]
    rec = Recorder(ib, tmp_path, cfg, crawler=None, port=4002, clock=lambda: now[0])
    rec.connect()
    rec.day = "2026-12-11"
    rec.store = Store(tmp_path, rec.day)
    rec.rec_since = now[0]
    rec.watch(["SPY", "NEWS", "PLAIN"])
    rec.reasons.update(NEWS=["news earnings #1"], PLAIN=["scanner HOT_BY_VOLUME #1"])
    for s, vol in (("NEWS", 100_000), ("PLAIN", 120_000)):
        t = rec.tickers[s]
        t.volume, t.last, t.close = vol, 10.0, 9.0
    rec.rerank()
    tk = rec.tickers["NEWS"]
    tk.ticks = [object()]
    for minute in (1, 2, 5):                 # minutes 3 and 4 get nothing
        now[0] = 1_000_000.0 + minute * 60 + 5
        rec.on_tickers([tk])
    now[0] = 1_000_000.0 + 6 * 60 + 30
    st = rec.status("recording")
    assert st["watching"] == {"NEWS": ["news earnings #1"], "PLAIN": ["scanner HOT_BY_VOLUME #1"], "SPY": ["core"]}
    assert {(e["symbol"], e["on"], e["slot"]) for e in st["hot_log"]} == {("NEWS", True, "catalyst"), ("PLAIN", True, "nonews")}
    q = st["quiet"]
    # whole minutes since the start: two empty ones in the middle and the last finished one
    assert q["missing"] == 3 and [g["minutes"] for g in q["gaps"]] == [2, 1] and q["minutes"] == 6


class DiskS3:
    """An R2 stand-in that keeps real copies, so a restore can be tested end to end."""
    def __init__(self, store):
        self.store = store

    def _p(self, key):
        return self.store / key

    def head_object(self, Bucket, Key):
        if not self._p(Key).exists():
            raise KeyError(Key)
        return {"ContentLength": self._p(Key).stat().st_size}

    def upload_file(self, path, bucket, key):
        import shutil
        self._p(key).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(path, self._p(key))

    def download_file(self, bucket, key, path):
        import shutil
        shutil.copy(self._p(key), path)

    def list_objects_v2(self, Bucket, Prefix, Delimiter=None, ContinuationToken=None):
        files = sorted(f.relative_to(self.store).as_posix() for f in self.store.rglob("*") if f.is_file())
        files = [k for k in files if k.startswith(Prefix)]
        if Delimiter:
            return {"CommonPrefixes": [{"Prefix": p} for p in sorted({Prefix + k[len(Prefix):].split("/")[0] + "/" for k in files})]}
        return {"Contents": [{"Key": k, "Size": self._p(k).stat().st_size} for k in files]}


def test_restore_test_proves_a_backup_is_usable(tmp_path):
    import json
    root, s3 = tmp_path / "of", DiskS3(tmp_path / "r2")
    for day in ("2026-11-01", "2026-12-07"):
        st = Store(root, day)
        st.event(1, None, "session_start")
        for k in range(50):
            st.add("l1", (1_000_000_000 * (k + 1), "ABC", 9.99, 500.0, 10.01, 300.0, 10.0, 100.0, 1e5 + k, 10.0, 10.0, 9.5, 0.0, 1e6, 1))
        st.flush()
    rep = backup.run(root, "2026-12-08", retention_days=21, s3=s3, bucket="b", analyse_days=False)
    assert not (root / "2026-11-01").exists()                       # pruned: R2 holds the only copy
    r = json.loads((root / "restore_test.json").read_text())
    assert rep["restore_test"]["ok"] and r["ok"] and r["day"] == "2026-11-01" and r["only_copy"] and r["problems"] == []
    assert r["rows"]["l1"] == 50 and r["files"] >= 2 and r["features_rows"] > 0 and r["matches_local"] is None
    assert not list(root.glob(".restore-*")) and (tmp_path / "r2" / "orderflow" / "2026-11-01").exists()
    assert not backup.restore_due(root, "2026-12-20") and backup.restore_due(root, "2026-12-08", every=0)
    assert "restore_test" not in backup.run(root, "2026-12-09", s3=s3, bucket="b", analyse_days=False)
    # a day still on the server is compared byte for byte; a damaged object is caught and re-tested the next night
    assert backup.restore_test(root, s3, "b", "2026-12-09", day="2026-12-07")["matches_local"] is True
    (tmp_path / "r2" / "orderflow" / "2026-12-07" / "l1.parquet").write_bytes(b"broken")
    bad = backup.restore_test(root, s3, "b", "2026-12-09", day="2026-12-07")
    assert not bad["ok"] and any("unreadable" in p for p in bad["problems"]) and len(bad["history"]) == 3
    assert backup.restore_due(root, "2026-12-10") and not backup.restore_due(root, "2026-12-09")


# --- liquid in-play slots (19 Dec 2026) ---------------------------------------------------------------------
def test_liquid_rule_is_labelled():
    """Places reserved for liquid in-play names follow a labelled rule. If this fails you changed the rule or the
    watchlist.liquid block of config/orderflow.yaml: give watchlist.selection a new label, describe the change in
    docs/orderflow.md ("Liquid in-play slots"), tell the research threads, and add the label and hash here."""
    import hashlib
    import inspect
    w = load_config()["watchlist"]
    blob = json.dumps(w["liquid"], sort_keys=True) + inspect.getsource(wl.liquid_rows) + inspect.getsource(wl.rank_reserved)
    digest = hashlib.sha1(blob.encode()).hexdigest()[:12]
    frozen = {"2026-12-19.liquid18": "10d8a19834f3"}
    assert frozen.get(w["selection"]) == digest, f"liquid rule changed: new label needed (hash now {digest})"


def test_liquid_rows_and_reserved_places():
    uni = {s: {} for s in ("NVDA", "MRNA", "PLTR", "ORCL", "TJX", "SPY")}
    news = [("MRNA", 0.9, "news clinical-trial #7"), ("PENNY", 0.9, "news offering #8")]
    scan = [("NVDA", 0, "MOST_ACTIVE_USD"), ("PLTR", 10, "HOT_BY_VOLUME"), ("PLTR", 40, "TOP_PERC_GAIN"), ("SMALL", 1, "TOP_PERC_GAIN")]
    rows = wl.liquid_rows(uni, news, [("ORCL", 5e7, "gap +11% pm $50.0m")], scan, earnings=["MRNA", "TJX"], wide=["ORCL"],
                          excluded=["TJX"])
    assert [r[0] for r in rows] == ["MRNA", "NVDA", "PLTR"]              # two catalysts first; wide, excluded, non-liquid out
    assert rows[0][2] == "liquid news clinical-trial, earnings today" and rows[2][2] == "liquid scanner HOT_BY_VOLUME"
    assert wl.liquid_rows(uni, scanner=scan, held=["PLTR"])[0][0] == "PLTR"   # a name already streaming is kept
    # 6 lines: 1 core + 2 reserved + the 3 best of the usual list; the two weakest usual names make room
    src = {"gap": [(s, 1.0, "gap") for s in ("G1", "G2", "G3")], "scanner": [("S1", 1.0, "scanner x"), ("S2", 0.5, "scanner x")],
           "news": [("MRNA", 0.9, "news clinical-trial #7")]}
    usual = [e.symbol for e in wl.rank(src, 6, ["SPY"])]
    got, only = wl.rank_reserved(src, 6, ["SPY"], ["TJX"], rows, reserve=2)
    assert usual == ["SPY", "G1", "G2", "S1", "G3", "MRNA"]
    assert [e.symbol for e in got] == ["SPY", "MRNA", "NVDA", "G1", "G2", "S1"] and only == {"NVDA"}
    assert got[1].reasons == ["news clinical-trial #7", "liquid news clinical-trial, earnings today"]
    assert wl.tags(got[2].reasons) == {"liquid"}
    assert wl.rank_reserved(src, 6, ["SPY"], [], [], reserve=2) == (wl.rank(src, 6, ["SPY"]), set())


def test_recorder_reserves_liquid_places_and_keeps_them_off_hot_slots(tmp_path, monkeypatch):
    cfg = load_config()
    cfg["lines"], cfg["watchlist"]["liquid"]["slots"] = 8, 2
    import pandas as pd
    now = [float(pd.Timestamp("2026-12-21 10:30", tz="America/New_York").timestamp())]
    ib = FakeIB()

    def scans(sub):
        names = ["NVDA", "PLTR", "ZZZ"] if sub.abovePrice >= 20 else ["SCN", "SC2", "SC3", "SC4", "SC5", "SC6"]
        return [SimpleNamespace(rank=i, contractDetails=SimpleNamespace(contract=SimpleNamespace(symbol=s))) for i, s in enumerate(names)]
    ib.reqScannerData = scans
    monkeypatch.setattr(wl, "read_switcher", lambda *a, **k: None)
    rec = Recorder(ib, tmp_path, cfg, crawler=None, port=4002, clock=lambda: now[0])
    rec.connect()
    rec.day = "2026-12-21"
    rec.store = Store(tmp_path, rec.day)
    rec.liquid_universe = {"NVDA": {}, "PLTR": {}, "ORCL": {}}
    rec.rebuild()
    assert rec.liquid_now == ["NVDA", "PLTR"] and rec.liquid_only == {"NVDA", "PLTR"}
    assert set(rec.tickers) == {"SPY", "QQQ", "IWM", "NVDA", "PLTR", "SCN", "SC2", "SC3"}       # 3 usual names, not 5
    assert rec.reasons["NVDA"] == ["liquid scanner TOP_PERC_GAIN"]
    for s, t in rec.tickers.items():                    # the liquid names are by far the most active ...
        t.volume, t.last, t.close = (9e7 if s in ("NVDA", "PLTR") else 1e5), 100.0, 95.0
    rec.rerank()
    assert not set(rec.hot) & {"NVDA", "PLTR"} and set(rec.hot) == {"SCN", "SC2", "SC3"}       # ... yet take no hot slot
    st = rec.status("recording")
    assert st["watch_selection"] == cfg["watchlist"]["selection"] and st["liquid"] == ["NVDA", "PLTR"]
    # a reserved name quoted wider than the limit in regular hours loses its place for the day
    rec.tickers["PLTR"].bid, rec.tickers["PLTR"].ask = 99.0, 100.0
    rec.tickers["NVDA"].bid, rec.tickers["NVDA"].ask = 99.99, 100.01
    rec.rebuild()
    assert "PLTR" in rec.liquid_wide and rec.liquid_now == ["NVDA"] and "PLTR" not in rec.tickers
    # the learned line limit cuts the list, so reserved names are never stuck behind names already streaming
    assert len(rec.tickers) == 8
    rec.line_cap = 7
    rec.rebuild()
    assert len(rec.tickers) == 7 and "NVDA" in rec.tickers and set(rec.hot) <= set(rec.tickers)
    rec.store.flush()
    from tradebot.orderflow import pool
    label, names = pool.watch_selection(tmp_path / rec.day)
    assert names == {"NVDA", "PLTR"} and label == "pre-liquid"          # no session start here, so no label event
    f = pool.stamp(pd.DataFrame({"symbol": ["NVDA", "SCN"], "bar": [1, 1]}), tmp_path / rec.day)
    assert list(f["liquid_inplay"]) == [True, False] and set(f["wl_sel"]) == {"pre-liquid"}


def test_switcher_picks_follow_the_data_repo_setting(tmp_path, monkeypatch):
    from tradebot.orderflow import watchlist as wl
    (tmp_path / "config").mkdir()
    assert wl.data_repo(tmp_path) == wl.CODE_REPO                         # no file
    (tmp_path / "config" / "data_repo.txt").write_text("# only a comment\n")
    assert wl.data_repo(tmp_path) == wl.CODE_REPO                         # empty setting: as before
    (tmp_path / "config" / "data_repo.txt").write_text("# where the data lives\nowner/data\n")
    assert wl.data_repo(tmp_path) == "owner/data"
    seen = []
    monkeypatch.setattr(wl, "data_repo", lambda root=None: "owner/data")
    monkeypatch.setattr(wl.requests, "get", lambda url, **k: seen.append(url) or type("R", (), {"status_code": 404})())
    assert wl.read_switcher(None, token="t") is None and "/repos/owner/data/contents/" in seen[0]
