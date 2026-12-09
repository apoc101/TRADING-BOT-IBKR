"""Hourly intraday pattern engine: the clock, the pattern reader, and the engine end to end on fake data."""
import json

import numpy as np
import pandas as pd
import pytest
import yaml

from tradebot.intraday import clock, patterns
from tradebot.intraday.engine import Engine, band_name
from tradebot.intraday.run import ROOT

NY = "America/New_York"
DAY = "2026-12-07"


def ny(t, day=DAY):
    return pd.Timestamp(f"{day} {t}", tz=NY).tz_convert("UTC")


# ---------------------------------------------------------------- clock
def test_first_run_is_1545_uk_and_follows_the_exchange_when_clocks_differ():
    w = clock.windows(*clock.rule_session(DAY))
    assert [x.key for x in w] == ["1030", "1130", "1230", "1330", "1430", "1530", "1600"] and w[-1].minutes == 30
    assert w[0].available_at.tz_convert("Europe/London").strftime("%H:%M:%S") == "15:45:30"
    # 15 March 2027: the US has moved its clocks, the UK has not. The window is still the exchange's first hour.
    w = clock.windows(*clock.rule_session("2027-03-15"))
    assert w[0].label == "09:30-10:30 New York" and w[0].available_at.tz_convert("Europe/London").strftime("%H:%M") == "14:45"


def test_holidays_and_half_days():
    for d in ("2026-11-26", "2026-12-25", "2027-01-01", "2027-03-26", "2026-07-03", "2027-06-18", "2026-12-05"):
        assert clock.rule_session(d) is None, d
    assert clock.rule_session("2026-12-31") is not None            # New Year's Day on a Friday is not moved back
    o, c = clock.rule_session("2026-11-27")                        # day after Thanksgiving: 13:00 close
    assert c.tz_convert(NY).strftime("%H:%M") == "13:00" and [x.key for x in clock.windows(o, c)] == ["1030", "1130", "1230", "1300"]


def test_only_finished_bars_older_than_the_delay_are_visible():
    assert clock.visible_until(ny("10:45:29")) == ny("10:25")       # the first hour is not complete on the feed yet
    assert clock.visible_until(ny("10:45:30")) == ny("10:30")


# ---------------------------------------------------------------- pattern reader
def bars(closes, vols=None, highs=None, lows=None):
    c = np.asarray(closes, float)
    o = np.r_[c[0], c[:-1]]
    t = [ny("09:30") + pd.Timedelta(minutes=5 * i) for i in range(len(c))]
    return pd.DataFrame({"t": t, "o": o, "h": np.maximum(o, c) if highs is None else highs,
                         "l": np.minimum(o, c) if lows is None else lows, "c": c,
                         "v": np.full(len(c), 1000.0) if vols is None else vols, "vw": (o + c) / 2})


def read(df, ws, we, **kw):
    g = patterns.grid(df, ny("09:30"), ny("09:30") + pd.Timedelta(minutes=5 * len(df)))
    return patterns.describe(g, ws, we, **kw)


def test_breakout_needs_volume_to_be_confirmed_and_failure_is_tagged():
    base = [10, 10.05, 10, 10.05, 10, 10.05, 10, 10.05, 10, 10.05, 10, 10.05]            # first hour: a flat range
    up = [10.1, 10.2, 10.3, 10.4, 10.5, 10.6, 10.7, 10.8, 10.9, 11.0, 11.1, 11.2]
    f, tags = read(bars(base + up, vols=[1000] * 12 + [3000] * 12), 12, 24)
    assert "breakout_confirmed" in tags and "continuation_up" in tags and f["move_class"] == "sustained"
    _, tags = read(bars(base + up, vols=[1000] * 24), 12, 24)
    assert "breakout_unconfirmed" in tags and "breakout_confirmed" not in tags
    fail = [10.1, 10.3, 10.5, 10.6, 10.4, 10.2, 10.1, 10.0, 9.99, 9.98, 9.97, 9.96]
    f, tags = read(bars(base + fail), 12, 24)
    assert "failed_breakout" in tags and f["move_class"] == "reversed"


def test_bull_flag_double_top_and_vwap_reclaim():
    pole = [10, 10.0, 10.0, 10.0, 10.3, 10.6, 10.9, 11.2]
    flag = [11.15, 11.1, 11.12, 11.05, 11.08, 11.02]
    _, tags = read(bars(pole + flag, vols=[1000] * 4 + [5000] * 4 + [800] * 6, highs=None), 0, 14)
    assert "bull_flag" in tags
    dt = [10, 10.3, 10.6, 10.9, 11.0, 10.8, 10.6, 10.4, 10.5, 10.7, 10.9, 11.0, 10.8, 10.6, 10.45]
    _, tags = read(bars(dt), 0, 15)
    assert "double_top" in tags
    v = [10, 9.9, 9.8, 9.7, 9.6, 9.6, 9.6, 9.7, 9.9, 10.1, 10.2, 10.3]
    _, tags = read(bars(v), 0, 12)
    assert "vwap_reclaim" in tags


def test_no_look_ahead_later_bars_cannot_change_a_reading():
    rng = np.random.default_rng(1)
    c = 10 * np.exp(np.cumsum(rng.normal(0, 0.004, 48)))
    a, b = bars(c), bars(np.r_[c[:24], c[24:] * 3])                  # same morning, wildly different afternoon
    assert read(a, 12, 24, prev_close=10, adv=1e5) == read(b, 12, 24, prev_close=10, adv=1e5)


def test_bands_are_signed():
    assert [band_name(x) for x in (0.02, -0.07, 0.12, -0.2, 0.15)] == ["up 0-5%", "down 5-10%", "up 10-15%", "down 15%+", "up 15%+"]


# ---------------------------------------------------------------- engine, end to end
class FakeAlpaca:
    """A small market of 5-minute bars. Refuses any request that reaches into the latest 15 minutes, as the real feed does."""

    def __init__(self):
        rng = np.random.default_rng(0)
        self.now, self.calls, rows = None, 0, []
        t = [ny("09:30") + pd.Timedelta(minutes=5 * i) for i in range(78)]
        syms = {"S" + chr(65 + i // 26) + chr(65 + i % 26): rng.normal(0, 0.0008, 78) for i in range(40)}
        syms["UPP"] = np.r_[np.full(12, np.log(1.22) / 12), np.full(12, 0.004), np.zeros(54)]      # +22% first hour, then drifts up
        syms["DWN"] = np.r_[np.full(12, np.log(0.80) / 12), np.zeros(66)]
        syms["LATE"] = np.r_[np.zeros(12), np.full(12, np.log(1.18) / 12), np.zeros(54)]            # quiet, then +18% in hour two
        syms["TJX"] = syms["UPP"]
        syms["FUNDX"] = syms["UPP"]
        for s, r in syms.items():
            c = 10 * np.exp(np.cumsum(r))
            o = np.r_[10.0, c[:-1]]
            rows += [(s, t[i], o[i], max(o[i], c[i]), min(o[i], c[i]), c[i], 10000, (o[i] + c[i]) / 2, 50) for i in range(78)]
        self.df = pd.DataFrame(rows, columns=["symbol", "t", "o", "h", "l", "c", "v", "vw", "n"])
        self.names = {s: "Common Stock" for s in syms} | {"FUNDX": "Direxion Daily 3X Bull ETF"}

    def assets(self):
        return [{"symbol": s, "name": n, "tradable": True, "exchange": "NASDAQ"} for s, n in self.names.items()]

    def calendar(self, a, b):
        return [{"date": DAY, "open": "09:30", "close": "16:00"}]

    def bars_page(self, p):
        self.calls += 1
        syms = set(p["symbols"].split(","))
        if p["timeframe"] == "1Day":
            assert p["end"] < DAY
            return {"bars": {s: [{"t": "2026-12-04T05:00:00Z", "o": 10, "h": 10, "l": 10, "c": 10.0, "v": 780000, "vw": 10, "n": 1}] for s in syms}}
        start, end = pd.Timestamp(p["start"]), pd.Timestamp(p["end"])
        assert end <= self.now - pd.Timedelta(minutes=15), "asked for bars inside the 15-minute delay"
        d = self.df[self.df["symbol"].isin(syms) & (self.df["t"] >= start)]
        step = 15 if p["timeframe"] == "15Min" else 5
        d = d.assign(b=d["t"].dt.floor(f"{step}min"))
        d = d[d["b"] <= end]
        g = d.groupby(["symbol", "b"]).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), v=("v", "sum"),
                                           vw=("vw", "mean"), n=("n", "sum")).reset_index()
        out = {}
        for s, x in g.groupby("symbol"):
            out[s] = [{"t": r.b.isoformat(), "o": r.o, "h": r.h, "l": r.l, "c": r.c, "v": r.v, "vw": r.vw, "n": r.n} for r in x.itertuples()]
        return {"bars": out}


def engine(tmp_path, alp, t):
    cfg = yaml.safe_load(open(ROOT / "config" / "intraday_patterns.yaml"))
    cfg["sample"]["controls"] = 10
    alp.now = ny(t)
    return Engine(tmp_path, alp, cfg, now=alp.now, log=lambda *a: None)


def obs(tmp_path, key):
    return pd.read_csv(tmp_path / "intraday_patterns" / "days" / DAY / f"obs_{key}.csv.gz").set_index("symbol")


def test_engine_hour_by_hour(tmp_path):
    alp = FakeAlpaca()
    base = tmp_path / "intraday_patterns"
    # 10:44 New York: the first hour has ended but the delayed feed does not show all of it. Nothing is recorded.
    engine(tmp_path, alp, "10:44").run()
    assert not (base / "days" / DAY / "hourly").exists()
    # 10:46: the first hour is analysed. Movers, a control group, never TJX, never a fund.
    engine(tmp_path, alp, "10:46").run()
    o = obs(tmp_path, "1030")
    assert o.loc["UPP", "band"] == "up 15%+" and o.loc["DWN", "band"] == "down 15%+" and o.loc["UPP", "sample"] == "mover"
    assert (o["sample"] == "control").sum() == 10 and not {"TJX", "FUNDX"} & set(o.index)
    assert o.loc[o["sample"] == "control", "weight"].iloc[0] == pytest.approx(41 / 10)      # each control row stands for 4.1 stocks
    sub = json.loads((base / "days" / DAY / "hourly" / "1030.json").read_text())
    assert [m["symbol"] for m in sub["1_significant_movers"]["up_15_plus"]] == ["UPP"]
    assert sub["analysis_period"] == "09:30-10:30 New York" and sub["data_available_at"].startswith("2026-12-07T10:45:30")
    assert "never live trading signals" in sub["data"]
    out = pd.read_csv(base / "days" / DAY / "outcomes.csv")
    assert out["fwd_1h"].isna().all()                                                        # nothing is known about later yet
    # 11:01: the next 15-minute pass. Nothing is due, so not a single request is made.
    calls = alp.calls
    assert engine(tmp_path, alp, "11:01").run()["did"] == "nothing due" and alp.calls == calls
    # 11:46: hour two is analysed and hour one's rows are revisited one hour on.
    engine(tmp_path, alp, "11:46").run()
    out = pd.read_csv(base / "days" / DAY / "outcomes.csv").set_index(["window", "symbol"])
    assert out.loc[(1030, "UPP"), "fwd_1h"] == pytest.approx(np.exp(0.048) - 1, abs=1e-4) and np.isnan(out.loc[(1030, "UPP"), "fwd_2h"])
    # LATE moved 18% in hour two: its quiet hour-one state is recorded as a "precursor" row, using hour-one data only.
    o1 = obs(tmp_path, "1030")
    assert o1.loc["LATE", "sample"] in ("precursor", "control") and abs(o1.loc["LATE", "win_ret"]) < 0.001
    assert obs(tmp_path, "1130").loc["LATE", "band"] == "up 15%+"
    tr = pd.read_csv(base / "days" / DAY / "transitions.csv")
    assert set(tr["band"]) >= {"up 15%+", "down 15%+", "up 0-5%"}
    # The 12:46 and 13:46 passes never ran. The 14:46 pass catches up all three windows in order.
    engine(tmp_path, alp, "14:46").run()
    assert sorted(p.stem for p in (base / "days" / DAY / "hourly").glob("*.json")) == ["1030", "1130", "1230", "1330", "1430"]
    q = json.loads((base / "queue.json").read_text())
    assert [p["id"][-4:] for p in q["pending"]] == ["1030", "1130", "1230", "1330", "1430"]   # all waiting for the research loop
    # The research loop acknowledges up to 12:30; only the later ones stay queued. After the close everything is revisited.
    (tmp_path / "autolab").mkdir()
    (tmp_path / "autolab" / "intraday_ack.json").write_text(json.dumps({"read_through": f"{DAY}T1230", "at": "x"}))
    engine(tmp_path, alp, "16:20").run()
    q = json.loads((base / "queue.json").read_text())
    assert [p["id"][-4:] for p in q["pending"]] == ["1330", "1430", "1530", "1600"]
    out = pd.read_csv(base / "days" / DAY / "outcomes.csv")
    assert out.loc[out["window"] < 1600, "fwd_close"].notna().all() and out.loc[out["window"] == 1600, "fwd_close"].isna().all()
    st = json.loads((base / "status.json").read_text())
    assert st["unfinished"] == []
    kb = json.loads((base / "knowledge.json").read_text())
    assert kb["days"] == 1 and kb["bands_next_hour"] and kb["early_signals"]
    # running the same moment again changes nothing (no doubled rows)
    n = len(out)
    engine(tmp_path, alp, "16:20").run(force=True)
    assert len(pd.read_csv(base / "days" / DAY / "outcomes.csv")) == n


def test_unread_submissions_raise_an_alert_and_are_never_dropped(tmp_path):
    alp = FakeAlpaca()
    e = engine(tmp_path, alp, "10:46")
    e.run()
    e.now = e.now + pd.Timedelta(hours=30)
    q = e.deliver([])
    assert len(q["pending"]) == 1 and "has not acknowledged 1 hourly submissions" in q["alert"]


def test_a_strong_pattern_becomes_one_backlog_idea(tmp_path):
    e = engine(tmp_path, FakeAlpaca(), "10:46")
    row = {"pattern": "vwap_reclaim", "direction": "bullish", "time_of_day": "early", "horizon": "1h", "rows": 180, "days": 16, "stocks": 120,
           "mean_pct": 1.4, "median_pct": 0.9, "vs_same_band_pct": 0.8, "t_by_day": 3.4, "control_mean_pct": 0.0, "followed_through_pct": 58.0,
           "net_in_direction_pct": 0.95, "best_median_pct": 2.1, "worst_median_pct": -1.2, "first_seen": "2026-11-01"}
    row["status"] = e._status(row, DAY)
    assert row["status"].startswith("strategy candidate")
    weak = dict(row, pattern="bull_flag", net_in_direction_pct=0.2)
    lucky = dict(row, pattern="double_top", direction="bearish", vs_same_band_pct=-0.8, t_by_day=-2.4)      # t of 2: not enough when 440 cells are watched
    for r in (weak, lucky):
        r["status"] = e._status(r, DAY)
        assert not r["status"].startswith("strategy")
    kb = {"patterns": [row, weak, lucky]}
    new = e.ideas(kb, DAY)
    assert [x["id"] for x in new] == ["H-vwap_reclaim-early-1h"] and new[0]["status"] == "queued for autolab gates" and new[0]["side"] == "long"
    assert new[0]["needs_tape"] is True                                                      # a 1-hour hold: test it on the tape first
    assert e.ideas(kb, DAY) == []                                                            # never sent twice
    assert len((tmp_path / "intraday_patterns" / "autolab_inbox.jsonl").read_text().splitlines()) == 1


# ---------------------------------------------------------------- order flow from the server's recorder
def test_tape_export_finished_windows_only(tmp_path):
    pytest.importorskip("pyarrow")
    from test_orderflow_research import synth_day
    from tradebot.intraday import tape
    synth_day(tmp_path / "of", minutes=75)                       # 09:30-10:45 New York on 9 Dec
    r = tape.export(tmp_path / "of", tmp_path / "out", now=pd.Timestamp("2026-12-09T15:31:00Z"))
    assert r["written"] == []                                    # 10:31: the hour ended but the last minute may not be flushed
    r = tape.export(tmp_path / "of", tmp_path / "out", now=pd.Timestamp("2026-12-09T15:33:00Z"))
    assert [w["window"] for w in r["written"]] == ["1030"]
    t = pd.read_csv(tmp_path / "out" / "2026-12-09" / "1030.csv").set_index("symbol")
    assert t.loc["ABC", "minutes"] == 60 and t.loc["ABC", "tape_minutes"] == 60 and t.loc["ABC", "depth_minutes"] == 60
    assert t.loc["ABC", "mid_start"] == pytest.approx(10.14, abs=0.006)                # nothing streamed earlier: the first minute's mid
    assert -1 <= t.loc["ABC", "trade_imb"] <= 1 and 0 <= t.loc["ABC", "buy_share"] <= 1
    # the window's numbers use bars before 10:30 only: adding later minutes changes nothing
    assert tape.export(tmp_path / "of", tmp_path / "out", now=pd.Timestamp("2026-12-09T15:45:00Z"))["written"] == []


def _tape_csv(base, day, key, rows):
    d = base / "server" / "intraday_tape" / day
    d.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(d / f"{key}.csv", index=False)


def test_tape_knowledge_and_hourly_section(tmp_path):
    e = engine(tmp_path, FakeAlpaca(), "10:46")
    rng = np.random.default_rng(3)
    for day in [f"2026-11-{d:02d}" for d in (2, 3, 4, 5, 6, 9)]:
        px = {f"T{i}": 10.0 for i in range(12)}
        for key in ("1030", "1130", "1230"):
            rows = []
            for s in px:
                imb = rng.uniform(-1, 1)
                rows.append({"symbol": s, "window": key, "minutes": 60, "tape_minutes": 60, "depth_minutes": 0,
                             "of_ret": 0.0, "mid_start": px[s], "mid_end": px[s], "trade_imb": imb, "l1_imb": rng.uniform(-1, 1),
                             "spread_bps": 20.0})
                px[s] = px[s] * (1 + 0.02 * imb + rng.normal(0, 0.01))     # buying this hour -> higher next hour, plus noise
            _tape_csv(tmp_path, day, key, rows)
    of = {r["feature"]: r for r in e.tape_knowledge("2026-12-09")}
    assert of["trade_imb"]["rank_corr_next_hour"] > 0.6 and of["trade_imb"]["days"] == 6
    assert abs(of["l1_imb"]["rank_corr_next_hour"]) < 0.5
    assert of["trade_imb"]["status"] == "needs further investigation"      # strong, but only 6 days: no idea sent yet
    # the hourly submission carries the window's order flow once the server has sent it
    e.run()
    sub = json.loads((tmp_path / "intraday_patterns" / "days" / DAY / "hourly" / "1030.json").read_text())
    assert sub["11_order_flow"]["status"].startswith("not received")
    _tape_csv(tmp_path, DAY, "1030", [{"symbol": "UPP", "window": "1030", "minutes": 60, "tape_minutes": 60, "depth_minutes": 60,
                                      "of_ret": 0.22, "mid_start": 10, "mid_end": 12.2, "trade_imb": 0.6, "l1_imb": 0.3,
                                      "depth_imb5_last": 0.2, "spread_bps": 15.0, "buy_share": 0.8, "block_share": 0.1}])
    live = pd.read_csv(tmp_path / "intraday_patterns" / "days" / DAY / "obs_1030.csv.gz", dtype={"symbol": str})
    sec = e.flow_section(DAY, clock.windows(*clock.rule_session(DAY))[0], live)
    assert sec["status"] == "received" and sec["movers_with_order_flow"][0]["symbol"] == "UPP"
    assert sec["movers_with_order_flow"][0]["trade_imb"] == 0.6


def test_triggers_and_tape_verdicts_link_with_the_research_loop(tmp_path):
    alp = FakeAlpaca()
    engine(tmp_path, alp, "10:46").run()
    base = tmp_path / "intraday_patterns" / "days" / DAY
    tr = pd.read_csv(base / "triggers_1030.csv", dtype={"symbol": str})
    obs = pd.read_csv(base / "obs_1030.csv.gz", dtype={"symbol": str})
    assert len(tr) == sum(len([x for x in str(t).split(";") if x]) for t in obs["tags"].fillna(""))     # one line per pattern that fired
    assert (tr["trigger_ns"] == int(ny("10:30").value)).all() and tr["streamed"].isna().all()   # order flow not arrived yet
    # the server's order-flow file arrives: the next run fills in which triggers the recorder was watching
    _tape_csv(tmp_path, DAY, "1030", [{"symbol": "UPP", "window": "1030", "minutes": 60, "tape_minutes": 0, "depth_minutes": 0,
                                      "of_ret": 0.2, "mid_start": 10, "mid_end": 12, "spread_bps": 10}])
    engine(tmp_path, alp, "11:46").run()
    tr = pd.read_csv(base / "triggers_1030.csv", dtype={"symbol": str})
    assert tr.loc[tr["symbol"] == "UPP", "streamed"].all() and not tr.loc[tr["symbol"] != "UPP", "streamed"].any()
    # the research loop's verdicts come back through its receipt and land in the knowledge base
    (tmp_path / "autolab").mkdir()
    (tmp_path / "autolab" / "intraday_ack.json").write_text(json.dumps(
        {"read_through": f"{DAY}T1130", "tape_notes": {"breakout_confirmed": {"verdict": "tape-confirmed", "n": 12}}}))
    kb = engine(tmp_path, alp, "11:46").knowledge(DAY)
    assert kb["tape_notes"]["breakout_confirmed"]["verdict"] == "tape-confirmed"
    assert all(r.get("tape_note", {}).get("verdict") == "tape-confirmed" for r in kb["patterns"] if r["pattern"] == "breakout_confirmed")
