"""Feature pipeline, tape report and historical-ticks backfill for the order-flow recorder (no IBKR needed)."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("pyarrow")

from tradebot.orderflow import backfill as B
from tradebot.orderflow import features as F
from tradebot.orderflow import report as R
from tradebot.orderflow.store import Store

T0 = int(datetime(2026, 12, 9, 14, 30, tzinfo=timezone.utc).timestamp() * 1e9)
S = 1_000_000_000


def synth_day(root, day="2026-12-09", minutes=40, seed=1):
    """A day where buying pressure in a minute is followed by a rise: imbalance should line up with fwd moves."""
    rng = np.random.default_rng(seed)
    st = Store(root, day)
    px = 10.0
    for m in range(minutes):
        push = 1 if (m // 5) % 2 == 0 else -1           # 5 minutes of buying, then 5 of selling
        for k in range(30):
            t = T0 + m * 60 * S + k * 2 * S
            bid, ask = round(px - 0.01, 2), round(px + 0.01, 2)
            st.add("l1", (t, "ABC", bid, 500.0, ask, 300.0 if push > 0 else 700.0, px, 100.0, 1e5 + m * 3000 + k * 100,
                          px, px, 9.5, 0.0, 1e6, 1))
            st.add("quotes", (t // S * S, t, "ABC", bid, ask, 500.0, 300.0 if push > 0 else 700.0))
            # 2 prints: at the ask when buying, at the bid when selling
            for j in range(2):
                p = ask if (push > 0) ^ (rng.random() < 0.2) else bid
                st.add("trades", (t // S * S, t + 1000 + j, "ABC", p, float(rng.integers(100, 2000)), "NSDQ", None,
                                  False, False))
            px = round(px + 0.005 * push, 3)
            # Level 2: rebuild a 3-level book each 2 s (insert on first pass, then update)
            for side in (0, 1):
                for pos in range(3):
                    op = 0 if (m == 0 and k == 0) else 1
                    pr = ask + 0.01 * pos if side == 0 else bid - 0.01 * pos
                    size = (200 if side == 0 else 400) if push > 0 else (400 if side == 0 else 200)
                    st.add("depth", (t + 5000, "ABC", pos, "NSDQ", op, side, pr, float(size)))
    st.add("l1", (T0, "XYZ", 5.0, 100.0, 5.02, 100.0, 5.01, 10.0, 1000.0, 5.0, 5.0, 5.0, 0.0, None, 1))
    st.flush()
    return st.day_dir


def test_features_build_and_validate(tmp_path):
    d = synth_day(tmp_path)
    f = F.build(d)
    abc = f[f.symbol == "ABC"].sort_values("bar")
    assert len(abc) == 40
    assert {"trade_imb", "ofi_norm", "depth_imb5", "spread_bps", "fwd_5", "speed", "vwap"} <= set(f.columns)
    # first minute is a buying minute: most volume at the ask, book heavier on the bid, positive imbalance
    first = abc.iloc[0]
    assert first.trade_imb > 0.3 and first.depth_imb5 > 0 and first.n_trades == 60
    assert 5 < first.spread_bps < 25
    # buying minutes move up next: fwd_1 of a buying minute is positive
    assert abc.iloc[1].fwd_1 > 0
    assert F.validate(f) == []
    out = F.write(d)
    assert out["with_trades"] == 1 and out["with_depth"] == 1 and (d / "features.parquet").exists()


def test_sign_trades_quote_and_tick_rule():
    tr = pd.DataFrame({"ts": [1, 2, 3, 4], "recv_ts": [10, 20, 30, 40], "symbol": ["A"] * 4,
                       "price": [10.02, 10.00, 10.01, 10.01], "size": [1.0] * 4})
    bbo = pd.DataFrame({"t": [5], "symbol": ["A"], "bid": [10.00], "ask": [10.02], "bid_size": [1.0], "ask_size": [1.0]})
    s = F.sign_trades(tr, bbo)["side"].tolist()
    assert s[:2] == [1, -1]          # at the ask = buy, at the bid = sell
    assert s[2] == 1                 # at the mid after a down-tick? 10.00 -> 10.01 is an up-tick: buy
    assert s[3] == 1                 # same price again: carries the last tick direction


def test_book_rebuild_insert_update_delete():
    d = pd.DataFrame({"ts": [1, 2, 3, 4], "symbol": ["A"] * 4, "position": [0, 0, 1, 0], "mm": [None] * 4,
                      "op": [0, 0, 1, 2], "side": [1, 1, 1, 1], "price": [10.0, 10.01, 10.0, 0], "size": [100.0, 50, 300, 0]})
    snap = F.book_snapshots(d, 10)
    # insert 10.00x100, insert 10.01x50 above it, update row 1 (10.00) to 300, delete row 0 -> only 10.00x300 left
    assert snap.iloc[-1].bid_depth5 == 300 and snap.iloc[-1].book_levels == 1


def test_tape_report(tmp_path):
    d = synth_day(tmp_path)
    out = R.write(d, tmp_path)
    assert out["hot"] == ["ABC"] and out["problems"] == []
    md = (d / "tape_report.md").read_text()
    assert "## ABC" in md and "trade_imb" in md
    assert "Level 2 sources: NSDQ 100%" in md
    assert (tmp_path / "reports" / f"{d.name}.md").exists()
    rep = json.loads((d / "tape_report.json").read_text())
    assert any(r["signal"] == "trade_imb" for r in rep["signals"])
    f = pd.read_parquet(d / "features.parquet") if (d / "features.parquet").exists() else F.build(d)
    ti = next(r for r in R.signal_table(f, "fwd_1") if r["signal"] == "trade_imb")
    assert ti["rank_corr"] > 0      # in the synthetic day, buying pressure precedes the next minute's rise


def test_backup_runs_analysis(tmp_path):
    from tradebot.orderflow.backup import run
    d = synth_day(tmp_path, day="2026-12-09")
    (d / "summary.json").write_text("{}")
    rep = run(tmp_path, "2026-12-10", 21, s3=None)
    assert rep["days"]["2026-12-09"]["analysis"]["hot"] == ["ABC"]
    assert (d / "features.parquet").exists() and (d / "tape_report.md").exists()


# ---- backfill --------------------------------------------------------------------------------------------------
class FakeHistIB:
    def __init__(self, per_second=3, accounts=("DU1",)):
        self.per_second, self.accounts, self.calls, self.connected = per_second, list(accounts), [], False

    def connect(self, host, port, clientId, readonly, timeout):
        assert readonly and clientId == 61
        self.connected = True

    def isConnected(self):
        return self.connected

    def disconnect(self):
        self.connected = False

    def managedAccounts(self):
        return self.accounts

    def sleep(self, s):
        pass

    def qualifyContracts(self, c):
        return [] if c.symbol == "GONE" else [SimpleNamespace(conId=7, symbol=c.symbol)]

    def reqHistoricalTicks(self, c, start, end, n, what, useRth, ignoreSize):
        self.calls.append((what, start))
        out, t = [], start.replace(microsecond=0)
        stop = datetime(2026, 12, 9, 15, 30, tzinfo=timezone.utc) + timedelta(hours=1)
        while len(out) < n and t < stop:
            for _ in range(self.per_second):
                if what == "TRADES":
                    out.append(SimpleNamespace(time=t, price=10.0, size=100.0, exchange="NSDQ", specialConditions="",
                                               tickAttribLast=SimpleNamespace(pastLimit=False, unreported=False)))
                else:
                    out.append(SimpleNamespace(time=t, priceBid=9.99, priceAsk=10.01, sizeBid=100.0, sizeAsk=200.0))
            t += timedelta(seconds=1)
        return out


def test_backfill_pages_and_writes(tmp_path):
    ib = FakeHistIB()
    bf = B.Backfill(ib, tmp_path, {"max_requests": 50, "gap_seconds": 0}, clock=lambda: 0.0)
    bf.connect()
    q = [{"date": "2026-12-09", "symbol": "ABC", "close": "10"}, {"date": "2026-12-09", "symbol": "GONE", "close": "1"}]
    st = bf.run(1e18, q)
    assert st["items"] == 2
    p = bf.progress
    assert p["2026-12-09|GONE"]["trades"] == "unknown"
    assert p["2026-12-09|ABC"]["trades"] == "done"
    # 09:30-10:30 NY = 3600 s x 3 prints, no duplicates or gaps across pages
    assert p["2026-12-09|ABC"]["n_trades"] == 3600 * 3
    assert p["2026-12-09|ABC"]["n_quotes"] == 1800 * 3
    f = F.build(tmp_path / "history" / "2026-12-09")
    assert f["n_trades"].sum() == 3600 * 3 and f["mid"].notna().all()


def test_backfill_cap_mismatch_and_live_refusal(tmp_path):
    bf = B.Backfill(FakeHistIB(), tmp_path, {"max_requests": 2, "gap_seconds": 0}, clock=lambda: 0.0)
    bf.connect()
    bf.run(1e18, [{"date": "2026-12-09", "symbol": "ABC", "close": "10"}])
    assert bf.progress["2026-12-09|ABC"]["trades"] == "partial"
    bf.run(1e18, [{"date": "2026-12-09", "symbol": "OLD", "close": "40"}])
    assert bf.progress["2026-12-09|OLD"]["trades"] == "mismatch"
    with pytest.raises(RuntimeError):
        B.Backfill(FakeHistIB(), tmp_path, port=4001).connect()
    with pytest.raises(RuntimeError):
        B.Backfill(FakeHistIB(accounts=("U123",)), tmp_path).connect()


def test_queue_and_stop_time(tmp_path):
    p = tmp_path / "m.csv"
    p.write_text("date,symbol,ret,gap,dollar_volume,close,rank\n2026-12-08,AAA,0.3,0,1e7,5,1\n2026-12-08,BBB,0.3,0,2e7,5,6\n"
                 "2024-12-01,CCC,0.3,0,1e7,5,1\n2026-12-01,TJX,0.3,0,9e9,5,1\n2026-12-05,DDD,0.3,0,1e7,5,2\n")
    q = B.load_queue(p, 5, "2025-01-01", {"2026-12-05|DDD": {"final": True}})
    assert [r["symbol"] for r in q] == ["AAA"]
    st = B.stop_time(datetime(2026, 12, 9, 2, 0, tzinfo=timezone.utc), "03:30")   # 21:00 NY -> 03:30 NY next day
    assert datetime.fromtimestamp(st, timezone.utc) == datetime(2026, 12, 9, 8, 30, tzinfo=timezone.utc)


def test_history_study_and_weekend_stop(tmp_path):
    from tradebot.orderflow import history_study as H
    ib = FakeHistIB()
    bf = B.Backfill(ib, tmp_path, {"max_requests": 50, "gap_seconds": 0}, clock=lambda: 0.0)
    bf.connect()
    bf.run(1e18, [{"date": "2026-12-09", "symbol": "ABC", "close": "10"}])
    # second day built from the synthetic recorder day, copied into the history layout
    d = synth_day(tmp_path / "rec")
    h2 = tmp_path / "history" / "2026-12-10"
    for s in ("trades", "quotes"):
        (h2 / s).mkdir(parents=True)
        for p in (d / s).glob("part-*.parquet"):
            (h2 / s / f"part-ABC{p.stem[-2:]}.parquet").write_bytes(p.read_bytes())
    out = H.run(tmp_path)
    assert out["name_days"] >= 1 and out["signals"] > 0
    md = (tmp_path / "history" / "study.md").read_text()
    assert "trade_imb" in md
    assert (h2 / "features.parquet").exists()
    # Friday 21:00 NY -> stops Monday 03:30 NY (runs through the weekend)
    fri = datetime(2026, 12, 12, 2, 0, tzinfo=timezone.utc)
    assert datetime.fromtimestamp(B.stop_time(fri, "03:30"), timezone.utc) == datetime(2026, 12, 14, 8, 30, tzinfo=timezone.utc)


def test_eod_bars(tmp_path):
    ib = FakeHistIB()

    def hist(c, end, dur, size, what, rth, formatDate=2):
        t0 = datetime(2026, 12, 9, 14, 30, tzinfo=timezone.utc)
        return [SimpleNamespace(date=t0 + timedelta(minutes=i), open=10.0, high=10.2, low=9.9, close=10.1,
                                volume=1000, average=10.05, barCount=12) for i in range(5)]
    ib.reqHistoricalData = hist
    bf = B.Backfill(ib, tmp_path, {"gap_seconds": 0}, clock=lambda: 0.0)
    bf.connect()
    out = bf.eod("2026-12-09", ["ABC", "GONE", "TJX"])
    assert out["done"] == 1
    df = pd.read_parquet(tmp_path / "eod" / "2026-12-09" / "bars.parquet")
    assert len(df) == 5 and {"vwap", "trades", "bid", "ask", "ask_max", "bid_min"} <= set(df.columns)
    assert bf.eod("2026-12-09", ["ABC"])["done"] == 1 and len(ib.calls) == 0   # resumable: no new requests


def test_eod_symbols_priority(tmp_path):
    synth_day(tmp_path, day="2026-12-11")                    # a Friday: ABC + XYZ on Level 1

    class Cr:
        pass
    import tradebot.orderflow.watchlist as wl
    orig = wl.crawler_sources
    wl.crawler_sources = lambda cr, day, since, mp: ({"news": [("NEWS1", 1.0, "x"), ("ABC", 1.0, "y")]}, {})
    try:
        fri = B.eod_symbols(tmp_path, "2026-12-11", {}, crawler=Cr())
        thu = B.eod_symbols(tmp_path, "2026-12-10", {}, crawler=Cr())
    finally:
        wl.crawler_sources = orig
    assert fri[:3] == ["ABC", "XYZ", "NEWS1"] and len(fri) > 4000 and "TJX" not in fri
    assert thu == ["NEWS1", "ABC"]


def test_pool_export(tmp_path):
    from tradebot.orderflow import pool
    d = synth_day(tmp_path, day="2026-12-09")
    F.write(d)
    out = pool.export(tmp_path)
    assert out["live"] == 1
    f = pd.read_parquet(tmp_path / "pool" / "live" / "2026-12-09.parquet")
    assert set(f["symbol"]) == {"ABC"} and "depth_imb5" in f and f["date"].iloc[0] == "2026-12-09"   # hot names only
    assert pool.export(tmp_path)["live"] == 0          # unchanged source: not rewritten


def test_picks_clean_gap_first(tmp_path):
    p = tmp_path / "m.csv"
    p.write_text("date,symbol,ret,gap,dollar_volume,close,rank\n"
                 "2026-12-08,LATE,0.3,0.25,1e7,5,1\n"          # after holdout
                 "2025-03-05,MOV,0.5,0.01,9e7,5,1\n"           # chosen by the day's move only
                 "2025-03-05,GAP,0.1,-0.30,1e6,5,9\n"          # big gap, low volume rank: clean pick
                 "2025-02-03,BOTH,0.4,0.40,5e7,5,2\n"
                 "2025-02-03,SMALL,0.3,0.10,1e7,5,7\n")        # neither
    pk = B.picks(p, 5, "2025-01-01")
    got = dict(zip(pk["symbol"], pk["pick"]))
    assert got == {"LATE": "gap+move", "MOV": "move", "GAP": "gap", "BOTH": "gap+move"}
    q = B.load_queue(p, 5, "2025-01-01", {}, holdout="2025-12-01")
    assert [r["symbol"] for r in q] == ["BOTH", "GAP", "MOV", "LATE"]   # clean pre-holdout oldest first
    assert q[0]["pick"] == "gap+move"


def test_backfill_spread_and_pool_picks(tmp_path):
    from tradebot.orderflow import pool
    d = synth_day(tmp_path / "rec")
    h = tmp_path / "history" / "2026-12-10"
    for s in ("trades", "quotes"):
        (h / s).mkdir(parents=True)
        for f in (d / s).glob("*.parquet"):
            (h / s / f.name).write_bytes(f.read_bytes())
    f = F.build(h)
    assert "qspread_bps" in f and f["spread_bps"].notna().any()      # no Level 1, spread from quotes
    f.to_parquet(h / "features.parquet")
    (tmp_path / "history" / "picks.csv").write_text("date,symbol,pick,gap,gap_rank,rank\n2026-12-10,ABC,gap,0.3,1,8\n")
    assert pool.export(tmp_path)["backfill"] == 1
    out = pd.read_parquet(tmp_path / "pool" / "backfill" / "2026-12-10.parquet")
    assert set(out.loc[out["symbol"] == "ABC", "pick"]) == {"gap"} and "spread_bps" in out


def test_pool_live_l1_all_names_with_reasons(tmp_path):
    from tradebot.orderflow import pool
    from tradebot.orderflow.store import Store
    d = synth_day(tmp_path, day="2026-12-09")
    st = Store(tmp_path, "2026-12-09")
    st.event(1, "ABC", "watch_add", None, ["gap +34% pm $45.6m", "news clinical-trial #11937", "streaming"])
    st.event(2, "ABC", "watch_add", None, ["scanner TOP_PERC_GAIN #2"])
    st.flush()
    F.write(d)
    assert pool.export(tmp_path)["live_l1"] == 1
    f = pd.read_parquet(tmp_path / "pool" / "live_l1" / "2026-12-09.parquet")
    assert {"l1_imb", "spread_bps", "fwd_5", "reasons"} <= set(f.columns) and "depth_imb5" not in f
    r = f.loc[f["symbol"] == "ABC", "reasons"].iloc[0]
    assert r == "gap +34% pm $45.6m; news clinical-trial; scanner TOP_PERC_GAIN"
    assert f["symbol"].nunique() == pd.read_parquet(d / "features.parquet")["symbol"].nunique()   # every name


def test_backfill_waits_out_gateway_reset(tmp_path, monkeypatch):
    monkeypatch.setattr(B.time, "sleep", lambda s: None)
    now = [0.0]

    class Flaky(FakeHistIB):
        down = 3                                    # refuses the next 3 connection attempts

        def connect(self, *a, **k):
            if self.down > 0:
                self.down -= 1
                now[0] += 60
                raise ConnectionRefusedError(111, "refused")
            super().connect(*a, **k)

    ib = Flaky()
    bf = B.Backfill(ib, tmp_path, {"max_requests": 50, "gap_seconds": 0}, clock=lambda: now[0])
    st = bf.run(1e9, [{"date": "2026-12-09", "symbol": "ABC", "close": "10"}])
    assert st["items"] == 1 and bf.progress["2026-12-09|ABC"]["final"]
    ib2 = Flaky()
    ib2.down = 10 ** 6                                # never comes back: stop at the night's end, don't crash
    bf2 = B.Backfill(ib2, tmp_path / "b", {"max_requests": 50, "gap_seconds": 0}, clock=lambda: now[0])
    assert bf2.run(now[0] + 600, [{"date": "2026-12-09", "symbol": "ABC", "close": "10"}])["items"] == 0


def test_eod_merge_mixed_decimal_parts(tmp_path):
    import decimal
    import pyarrow as pa
    import pyarrow.parquet as pq
    d = tmp_path / "eod" / "2026-12-10"
    d.mkdir(parents=True)
    for sym, px, prec in (("AAA", "1.2345", (5, 4)), ("BBB", "12.34", (4, 2))):
        t = pa.table({"ts": [1], "symbol": [sym], "open": pa.array([decimal.Decimal(px)], pa.decimal128(*prec))})
        pq.write_table(t, d / f"part-{sym}.parquet")
    bf = B.Backfill(FakeHistIB(), tmp_path, {"gap_seconds": 0}, clock=lambda: 0.0)
    bf.eod("2026-12-10", [], None)
    out = pq.read_table(d / "bars.parquet")
    assert out.schema.field("open").type == pa.float64() and out.num_rows == 2


def test_pool_rows_carry_selection_and_slot(tmp_path):
    from tradebot.orderflow import pool
    from tradebot.orderflow.store import Store
    d = synth_day(tmp_path, day="2026-12-11")
    F.write(d)
    f0 = pd.read_parquet(d / "features.parquet")
    bars = sorted(f0.loc[f0["symbol"] == "ABC", "bar"].astype("int64"))
    st = Store(tmp_path, "2026-12-11")
    st.event(bars[0] - 5, None, "selection", "2026-12-11.strata3", {"strata": ["catalyst", "nonews", "flex"]})
    st.event(bars[1], "ABC", "hot_on", "catalyst", {"score": 1.0, "slot": "catalyst", "sel": "2026-12-11.strata3"})
    st.flush()
    import os
    os.utime(d / "features.parquet")
    pool.export(tmp_path)
    for kind in ("live", "live_l1"):
        f = pd.read_parquet(tmp_path / "pool" / kind / "2026-12-11.parquet")
        assert set(f["sel"]) == {"2026-12-11.strata3"}
        abc = f[f["symbol"] == "ABC"].sort_values("bar")
        assert pd.isna(abc["hot_slot"].iloc[0]) and set(abc["hot_slot"].dropna()) == {"catalyst"}
        assert abc["hot_slot"].notna().sum() >= len(abc) - 2
    # a day recorded before the freeze says so
    d2 = synth_day(tmp_path, day="2026-12-09")
    F.write(d2)
    pool.export(tmp_path)
    assert set(pd.read_parquet(tmp_path / "pool" / "live_l1" / "2026-12-09.parquet")["sel"]) == {"pre-freeze"}


def test_gap_file_and_spread_bands(tmp_path):
    from tradebot.orderflow import quality as Q
    day = "2026-12-10"
    t0 = Q._ns(day, "09:30")
    rows = []
    for m in range(390):
        if 60 <= m < 100:                 # 10:30-11:10 nothing arrives
            continue
        names = ["A", "B"] if 200 <= m < 215 else [f"S{i}" for i in range(10)]     # 12:50-13:05 thin
        for s in names:
            rows.append({"bar": t0 + m * Q.MIN, "symbol": s, "l1_updates": 5, "mid": 4.0 if s != "A" else 30.0,
                         "spread_bps": 40.0 if s != "A" else 8.0, "volume": 5000.0})
    feat = pd.DataFrame(rows)
    g = Q.gaps(feat, day)
    kinds = {(x["from"], x["to"], x["kind"]) for x in g["gaps"]}
    assert ("10:30", "11:10", "no_data") in kinds and ("12:50", "13:05", "thin") in kinds
    assert ("04:00", "09:30", "no_data") in kinds and g["names_usual_rth"] == 10
    assert g["rth_coverage_pct"] == round(100 * (390 - 55) / 390, 1)
    sp = Q.spreads_live(feat, day)
    assert set(sp["part"]) == {"open5", "open", "mid", "close"} and set(sp["source"]) == {"l1"}
    s1 = sp[(sp["symbol"] == "S1") & (sp["part"] == "open5")].iloc[0]
    assert s1["n_min"] == 5 and abs(s1["spread_bps_median"] - 40) < 1e-6
    bars = pd.DataFrame({"ts": [t0, t0 + Q.MIN], "symbol": ["E", "E"], "bid": [9.95, 9.95], "ask": [10.05, 10.05],
                         "volume": [1e5, 1e5], "vwap": [10.0, 10.0]})
    e = Q.spreads_eod(bars, day)
    assert set(e["source"]) == {"eod"} and abs(e["spread_bps_median"].iloc[0] - 100) < 0.01
    d = tmp_path / day
    d.mkdir()
    feat.to_parquet(d / "features.parquet")
    (tmp_path / "eod" / day).mkdir(parents=True)
    bars.to_parquet(tmp_path / "eod" / day / "bars.parquet")
    assert Q.export(tmp_path) == {"gaps": 1, "spreads": 1}
    assert Q.export(tmp_path) == {"gaps": 0, "spreads": 0}
    b = json.loads((tmp_path / "pool" / "spread_bands.json").read_text())
    cell = [c for c in b["cells"] if c["part"] == "open" and c["price_band"] == "2-5"][0]
    assert cell["dollar_vol_band"] == "5-20m" and cell["spread_bps_median"] == 40.0 and cell["half_spread_bps_median"] == 20.0
    assert b["sources"] == {"l1": 12, "eod": 1} and "1-3m" in b["dollar_vol_bands"]


def test_tracking_history(tmp_path):
    from tradebot.orderflow import history as H, pool
    from tradebot.orderflow.store import Store
    d = synth_day(tmp_path, day="2026-12-09")
    F.write(d)
    bars = sorted(pd.read_parquet(d / "features.parquet")["bar"].astype("int64"))
    st = Store(tmp_path, "2026-12-09")
    st.event(bars[0] - 5, None, "selection", "2026-12-11.strata3", {})
    st.event(bars[0], "ABC", "watch_add", None, ["gap +34% pm $45.6m", "news clinical-trial #11937"])
    st.event(bars[2], "ABC", "hot_on", "catalyst", {"slot": "catalyst"})
    st.event(bars[12], "ABC", "hot_off")
    st.event(bars[3], "ABC", "crawler_signal", "11937", {"label": "clinical-trial", "title": "ABC reports Phase 2 data",
                                                         "published_at": "2026-12-11T12:00:00Z"})
    st.event(bars[4], "ABC", "halt", "LUDP", {})
    st.flush()
    import os
    os.utime(d / "features.parquet")
    out = pool.export(tmp_path)
    assert out["history"] == 1 and "history_error" not in out
    h = json.loads((tmp_path / "pool" / "tracked_history.json").read_text())
    day = h["days"][0]
    r = [x for x in day["rows"] if x["s"] == "ABC"][0]
    assert day["sel"] == "2026-12-11.strata3" and day["hot_names"] == 1
    assert r["why"] == ["gap +34% pm $45.6m", "news clinical-trial"] and r["hot"] == {"catalyst": 10}
    assert r["news"][0]["title"] == "ABC reports Phase 2 data" and r["halts"] == 1 and r["min"] == 40
    assert pool.export(tmp_path)["history"] == 0
    # the per-stock minute series behind the ticker panel's order-flow chart
    assert out["tape"] == 1 and pool.export(tmp_path)["tape"] == 0
    raw = (tmp_path / "dash" / "tape" / "2026-12-09.json").read_text()
    assert raw.startswith('{"date":"2026-12-09"')          # the dashboard Worker checks this prefix
    a = json.loads(raw)["syms"]["ABC"]
    assert len(a["t"]) == len(a["p"]) == len(a["v"]) == 40 and a["t"] == sorted(a["t"])
    m0 = int(pd.Timestamp("2026-12-09 04:00", tz="America/New_York").value)
    mm = lambda i: (bars[i] - m0) // 60_000_000_000
    assert a["hot"] == [[mm(2), mm(12), "catalyst"]] and a["halts"] == [mm(4)]
    assert a["news"] == [[mm(3), "clinical-trial", "ABC reports Phase 2 data"]]
    assert all(-100 <= x <= 100 for x in a["i"]) and all(0 <= x <= 100 for x in a["b"] if x is not None) and a["o"][0] > 0
    assert not (tmp_path / "pool" / "tape").exists()        # not mirrored to paper-log


def test_halts_file_for_research(tmp_path):
    from tradebot.orderflow import history as H
    from tradebot.orderflow.store import Store
    st = Store(tmp_path, "2026-12-09")
    t = int(pd.Timestamp("2026-12-09 15:00", tz="UTC").value)
    st.event(t, "XYZ", "halt", "LUDP", {"halt_id": 7, "reason": "volatility pause", "news_halt": False, "watched": False})
    st.event(t + 300 * 10**9, "XYZ", "resume", "LUDP", {"halt_id": 7, "watched": True})
    st.event(t + 60 * 10**9, "NEWS", "halt", "T1", {"halt_id": 8, "reason": "news pending", "news_halt": True})
    st.event(t + 90 * 10**9, "ABC", "ibkr_halted", "1.0")
    st.event(t + 150 * 10**9, "ABC", "ibkr_resumed", "0.0")
    st.flush()
    assert H.export_halts(tmp_path) == 0                       # the session has not finished yet
    (tmp_path / "2026-12-09" / "summary.json").write_text("{}")
    assert H.export_halts(tmp_path) == 1 and H.export_halts(tmp_path) == 0
    h = pd.read_csv(tmp_path / "pool" / "halts" / "2026-12-09.csv")
    assert list(h.columns) == H.HALT_COLS and list(h["symbol"]) == ["XYZ", "NEWS", "ABC"]
    x = h.iloc[0]
    assert x["halted_at"] == "2026-12-09T15:00:00+00:00" and x["resumed_at"] == "2026-12-09T15:05:00+00:00"
    assert x["halt_code"] == "LUDP" and x["source"] == "crawler" and bool(x["watched"]) and int(x["halt_id"]) == 7
    assert pd.isna(h.iloc[1]["resumed_at"]) and bool(h.iloc[1]["news_halt"])
    assert h.iloc[2]["source"] == "ibkr" and h.iloc[2]["resumed_at"] == "2026-12-09T15:02:30+00:00"


def test_backfill_one_stop_never_into_the_recording_day():
    u = lambda *a: datetime(*a, tzinfo=timezone.utc)
    # a retry at 01:23 New York on Friday 18 Dec stops at 03:30 that morning ...
    assert datetime.fromtimestamp(B.stop_time(u(2026, 12, 18, 6, 23), "03:30"), timezone.utc) == u(2026, 12, 18, 8, 30)
    # ... and a start inside a weekday's recording hours (03:30-20:05 New York) does nothing at all: on 18 Dec the
    # stop was worked out again at 03:30, came out as Monday, and the run went on into the session
    for t in (u(2026, 12, 18, 8, 30), u(2026, 12, 18, 14, 0), u(2026, 12, 19, 0, 30)):
        assert B.stop_time(t, "03:30") == t.timestamp()
    # Saturday and Sunday starts run to Monday 03:30
    assert datetime.fromtimestamp(B.stop_time(u(2026, 12, 20, 2, 9), "03:30"), timezone.utc) == u(2026, 12, 21, 8, 30)
    # the bars are for the last finished session, whatever day the run starts on
    assert B.eod_day(u(2026, 12, 19, 1, 45)) == "2026-12-18"      # Friday 20:45 New York
    assert B.eod_day(u(2026, 12, 18, 6, 23)) == "2026-12-17"      # Friday 01:23: Thursday's session
    assert B.eod_day(u(2026, 12, 20, 2, 9)) == "2026-12-18"       # Saturday night: still Friday's
    assert B.eod_day(u(2026, 12, 21, 7, 0)) == "2026-12-18"       # Monday 02:00
    # the bars take at most half of the run
    assert B.eod_stop(100.0, 300.0) == 200.0 and B.eod_stop(400.0, 300.0) == 400.0


def test_backfill_waits_when_ibkr_does_not_answer(tmp_path):
    waits = []

    class Silent(FakeHistIB):
        quiet = 2

        def sleep(self, s):
            waits.append(s)

        def qualifyContracts(self, c):
            if self.quiet > 0:
                self.quiet -= 1
                raise TimeoutError()
            return super().qualifyContracts(c)

    ib = Silent()
    bf = B.Backfill(ib, tmp_path, {"max_requests": 50, "gap_seconds": 0, "stall_wait": 300}, clock=lambda: 0.0)
    bf.connect()
    q = [{"date": "2026-12-09", "symbol": s, "close": "10"} for s in ("AAA", "BBB", "ABC")]
    st = bf.run(1e18, q)
    # the two names asked while IBKR was silent are neither written off as unknown nor counted as attempts
    assert st["items"] == 1 and list(bf.progress) == ["2026-12-09|ABC"] and waits.count(300.0) == 2


def test_eod_merge_trade_counts_int_and_missing(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    d = tmp_path / "eod" / "2026-12-10"
    d.mkdir(parents=True)
    pq.write_table(pa.table({"ts": [1], "symbol": ["AAA"], "trades": pa.array([5], pa.int64())}), d / "part-AAA.parquet")
    pq.write_table(pa.table({"ts": [1], "symbol": ["BBB"], "trades": pa.array([float("nan")], pa.float64())}),
                   d / "part-BBB.parquet")
    B.Backfill(FakeHistIB(), tmp_path, {"gap_seconds": 0}, clock=lambda: 0.0).eod("2026-12-10", [], None)
    assert pq.read_table(d / "bars.parquet").num_rows == 2
