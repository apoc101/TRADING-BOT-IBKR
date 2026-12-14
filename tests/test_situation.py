"""The shared situation labels and the conditions record (docs/situations.md)."""
import gzip
import json

import pandas as pd

from tradebot.situation import labels, record, run


def test_event_first_match_wins_and_thresholds_are_fixed():
    assert labels.event(gap=0.2, catalyst="offering", halted=True) == "halt_reopen"
    assert labels.event(gap=0.2, catalyst="offering") == "offering"
    assert labels.event(gap=-0.01, catalyst="reverse split") == "reverse_split"
    assert labels.event(gap=0.06, catalyst="fda/clinical") == "news_gap_up"
    assert labels.event(gap=-0.06, catalyst="no news") == "no_news_gap_down"
    assert labels.event(gap=0.01, move=0.12, catalyst="price-only") == "no_news_mover_up"
    assert labels.event(gap=0.01, move=-0.07, catalyst="analyst") == "news_mover_down"
    assert labels.event(gap=0.049, move=0.049, catalyst="analyst") == "news_no_move"
    assert labels.event(gap=None, move=None, catalyst=None) == "quiet"
    assert labels.event(gap=float("nan"), move="x") == "quiet"
    for g, m, c, h in [(0.1, 0.2, "m&a", False), (None, None, None, True), (0, 0, "earnings", False)]:
        assert labels.event(gap=g, move=m, catalyst=c, halted=h) in labels.EVENTS


def test_one_vocabulary_reuses_the_other_loops_definitions():
    from tradebot.intraday import engine, patterns
    assert labels.BULL is patterns.BULL and labels.BEAR is patterns.BEAR
    for r in (-0.2, -0.12, -0.07, -0.01, 0.0, 0.03, 0.05, 0.1, 0.15, 0.4):
        assert labels.move_band(r) == engine.band_name(r)
    assert labels.tape("bull_flag;vol_spike") == "bull" and labels.tape(["vwap_loss", "bull_flag"]) == "mixed"
    assert labels.tape("vol_spike") == "" and labels.tape(None) == ""
    # the market layers are the research loop's, by name
    src = open("research/autolab/scenarios.py").read()
    for layer in (*labels.MARKET_LAYERS, labels.STOCK_LAYER):
        assert f'"{layer}"' in src
    assert labels.cell({"vix": "20-30", "spy_trend": "down", "movers": "normal"}) == "20-30|down|normal"
    assert labels.cell({"vix": "20-30"}) == ""
    assert labels.key("news_gap_up", "fda/clinical") == "news_gap_up:fda/clinical"
    assert labels.key("offering", "offering") == "offering" and labels.key("no_news_gap_up", "no news") == "no_news_gap_up"


def test_backtest_and_live_build_the_same_record():
    bands = {"vix": "<20", "spy_trend": "up", "spy_vol": "quiet", "movers": "hot", "follow": "running"}
    live = record.build("ABC", date="2026-12-11", time="10:46", source="setup", gap=0.08, move=0.11, catalyst="fda/clinical",
                        patterns="bull_flag;rvol_high", bands=bands, market_cap=5e8)
    assert list(live) == record.COLUMNS
    assert (live["event"], live["move"], live["tape"], live["tier"], live["cell"]) == ("news_gap_up", "up 10-15%", "bull", "small", "<20|up|hot")
    trades = pd.DataFrame([{"sym": "ABC", "entry_date": "2026-12-11", "gap": 0.08, "move": 0.11, "patterns": "bull_flag;rvol_high",
                            "net": 0.02, **bands},
                           {"sym": "XYZ", "entry_date": "2026-12-11", "gap": -0.2, "move": None, "patterns": None, "net": -0.01, **bands}])
    news = pd.DataFrame([{"date": "2026-12-11", "sym": "ABC", "catalyst": "fda/clinical"}])
    t = record.tag_trades(trades, news)
    for k in ("event", "catalyst", "key", "move", "tape", "cell"):
        assert t.loc[0, k] == live[k]
    assert t.loc[1, "event"] == "no_news_gap_down" and t.loc[1, "move"] == "down 15%+"
    by = record.by_situation(t)
    assert by.loc["news_gap_up", "n"] == 1 and bool(by.loc["news_gap_up", "thin"])


def _state(tmp_path):
    day = "2026-12-11"
    (tmp_path / "autolab").mkdir()
    (tmp_path / "autolab" / "scenarios.json").write_text(json.dumps({"now": {"as_of": day, "vix": "20-30", "spy_trend": "down",
                                                                           "spy_vol": "stormy", "movers": "normal", "follow": "fading",
                                                                           "stock_vol": {"HELD": "hot"}}}))
    d = tmp_path / "days" / day
    d.mkdir(parents=True)
    (d / "premarket.csv").write_text("as_of_ny,symbol,gap_pct\n09:17,GAPR,-6.5\n09:17,FLAT,1.0\n")
    (d / "scan.csv").write_text("as_of_ny,symbol,day_change_pct,halted_24h\n10:46,HELD,0.4,\n10:46,TJX,9.0,\n")
    (d / "setups.jsonl").write_text(json.dumps({"symbol": "OFFR", "strategy": "strategy_switch_book", "evidence": {"part": "gap_hold_long"}}) + "\n"
                                    + json.dumps({"symbol": "TJX", "strategy": "reclaim"}) + "\n")
    (tmp_path / "state.json").write_text(json.dumps({"positions": [{"symbol": "HELD", "sleeve": "reclaim70"}]}))
    c = tmp_path / "crawler" / "days" / day
    c.mkdir(parents=True)
    sig = lambda **k: json.dumps({"first_seen_at": "2026-12-11T13:00:00Z", **k})
    (c / "signals.jsonl").write_text("\n".join([
        sig(ticker="OFFR", type="sec-prospectus", label="offering", title="Prospectus", market_cap=2e8),
        sig(ticker="GAPR", type="news", label="news", title="Analyst cuts price target", data={"roundup": True}),
        sig(ticker="MOVR", type="trading-halt", label="volatility pause", title=""),
        sig(ticker="OLD", type="news", label="news", title="FDA approves", first_seen_at="2026-12-10T15:00:00Z")]) + "\n")
    o = tmp_path / "intraday_patterns" / "days" / day
    o.mkdir(parents=True)
    with gzip.open(o / "obs_1030.csv.gz", "wt") as fh:
        fh.write("window,symbol,sample,tags,gap,day_ret,rvol\n1030,MOVR,mover,bear_flag;vwap_loss,0.01,-0.12,3.1\n1030,CTRL,control,,0,0.01,1\n")
    return tmp_path, pd.Timestamp("2026-12-11 15:47", tz="UTC")


def test_live_step_reads_saved_files_and_logs_only_changes(tmp_path):
    state, now = _state(tmp_path)
    s = run.one_pass(state, now)
    rows = {r["sym"]: r for r in s["rows"]}
    assert set(rows) == {"OFFR", "GAPR", "MOVR", "HELD"}                 # TJX never; FLAT and CTRL are not in play
    assert rows["OFFR"]["event"] == "offering" and rows["OFFR"]["tier"] == "micro" and rows["OFFR"]["strategy"] == "gap_hold_long"
    assert rows["GAPR"]["event"] == "no_news_gap_down"                    # a roundup story is not a catalyst
    assert rows["MOVR"]["event"] == "halt_reopen" and rows["MOVR"]["tape"] == "bear" and rows["MOVR"]["move"] == "down 10-15%"
    assert rows["HELD"]["event"] == "quiet" and rows["HELD"]["source"] == "position"
    assert rows["HELD"]["cell"] == "20-30|down|normal" and rows["HELD"]["spy_vol"] == "stormy"
    assert rows["HELD"]["stock_vol"] == "hot" and rows["HELD"]["follow"] == "fading" and rows["OFFR"]["stock_vol"] == ""
    assert s["added"] == 4
    assert run.one_pass(state, now + pd.Timedelta(minutes=15))["added"] == 0          # nothing changed: nothing logged
    with gzip.open(state / "intraday_patterns" / "days" / "2026-12-11" / "obs_1130.csv.gz", "wt") as fh:
        fh.write("window,symbol,sample,tags,gap,day_ret,rvol\n1130,MOVR,mover,vwap_reclaim,0.01,-0.04,2.0\n")
    assert run.one_pass(state, now + pd.Timedelta(hours=1))["added"] == 1
    hist = [r for r in record.read(state, "2026-12-11") if r["sym"] == "MOVR"]
    assert [r["tape"] for r in hist] == ["bear", "bull"] and hist[-1]["time"] == "11:47"


def test_prior_close_skips_the_weekend():
    assert str(run.prior_close(pd.Timestamp("2026-12-14 14:00", tz="UTC"))) == "2026-12-11 16:00:00-05:00"
