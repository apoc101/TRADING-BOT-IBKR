import json

import pandas as pd
import yaml

from tradebot import control, execution
from tradebot.analyst import pipeline
from tradebot.paper.run import ROOT

DAY = "2026-12-07"


def cfgs():
    load = lambda p: yaml.safe_load(open(ROOT / "config" / p))  # noqa: E731
    return load("squeeze.yaml"), load("analyst.yaml")


def test_empty_log_reads_cleanly(tmp_path):
    p = pipeline.review(tmp_path, DAY, [], *cfgs())
    assert p["crawler"] is None and p["squeeze"] is None and p["fills"] is None and p["overseer"] is None
    assert p["funnel"]["setups"] == 0 and p["suggestions"] == [] and "unread" not in p
    assert "Nothing needs your attention" in "\n".join(pipeline.report_lines(p))


def test_review_covers_every_bot_and_only_suggests(tmp_path):
    q = {"bp": 99.5, "ap": 100.5}                                          # a 1% wide quote: every fill costs 0.5% against the mid
    for i in range(10):
        execution.record(tmp_path, date=DAY, time="10:16:00", strategy="reclaim", sleeve="reclaim70", symbol=f"S{i}", side="buy", why="entry (ask)",
                         qty=5, order_type="limit" if i else "market", fill_price=100.5, q=q)
    d = tmp_path / "days" / DAY
    d.mkdir(parents=True)
    (d / "overseer.jsonl").write_text("\n".join(json.dumps(x) for x in [
        dict(time="10:16:00", status="ok", findings=[]),
        dict(time="10:31:00", status="alert", findings=["alert: Broker and the bot's records disagree: AAA"])]) + "\n")
    control.set_halt(tmp_path, "overseer", "Broker and the bot's records disagree: AAA")
    sq = tmp_path / "squeeze"
    (sq / "days" / DAY).mkdir(parents=True)
    (sq / "state.json").write_text(json.dumps({"positions": [dict(symbol="SQZ", qty=8, sleeve="squeeze")]}))
    pd.DataFrame([dict(sleeve="squeeze", symbol="OLD", entry_price=30.0, qty=8, exit_date=DAY, net_usd=12.0)]).to_csv(sq / "trades.csv", index=False)
    (sq / "days" / DAY / "events.jsonl").write_text(json.dumps(dict(kind="signal", symbol="HTB", why="hard to borrow at Alpaca (paper can't short it)")) + "\n")
    (tmp_path / "crawler").mkdir()
    (tmp_path / "crawler" / "latest.json").write_text(json.dumps(dict(configured=True, health=dict(ok=False, reasons=["sec feed stale"]), errors=[], shape_problems=[])))
    events = [dict(kind="signal", decision="buy"), dict(kind="signal", decision="buy"), dict(kind="signal", decision="skip", why="score"),
              dict(kind="entry", sleeve="reclaim70"), dict(kind="entry", sleeve="random"), dict(kind="unfilled", sleeve="reclaim70")]
    before = {f: f.read_bytes() for f in (ROOT / "config").glob("*.yaml")}
    p = pipeline.review(tmp_path, DAY, events, *cfgs())
    assert {f: f.read_bytes() for f in (ROOT / "config").glob("*.yaml")} == before        # the reviewer never edits a setting
    assert p["funnel"] == dict(setups=3, decided_buy=2, filled=1, unfilled=1, no_usable_price=0, rejected_by_limits=0)
    assert p["fills"]["all_time"]["avg_cost_vs_mid_pct"] == 0.5 and p["fills"]["today"]["market_orders"] == 1
    assert p["squeeze"]["sleeves"]["squeeze"]["net_usd"] == 12.0 and p["squeeze"]["open_symbols"] == ["SQZ"]
    assert p["squeeze"]["skip_reasons"] == {"hard to borrow at Alpaca": 1}
    assert p["overseer"]["halted"] and p["overseer"]["checks"] == 2 and len(p["overseer"]["alerts"]) == 1
    text = " | ".join(p["suggestions"])
    for want in ("switched off", "Overseer alert", "0.50% against the mid", "market order", "1 of 2 buy decisions", "sec feed stale"):
        assert want in text, want
    rep = "\n".join(pipeline.report_lines(p))
    assert "TRADING OFF" in rep and "Squeeze shorts" in rep and "1 of 2 checks clear" in rep


def test_a_warning_that_cleared_during_the_day_is_reported_as_cleared(tmp_path):
    d = tmp_path / "days" / DAY
    d.mkdir(parents=True)
    w = "warn: Broker and records differ (check 1 of 2 before acting): AAA"
    (d / "overseer.jsonl").write_text("\n".join(json.dumps(x) for x in [
        dict(time="09:47:00", status="warn", findings=[w]), dict(time="10:02:00", status="ok", findings=[])]) + "\n")
    o = pipeline.overseer(tmp_path, DAY)
    assert o["cleared"] == [w] and o["warnings"] == [w]
    rep = "\n".join(pipeline.report_lines(pipeline.review(tmp_path, DAY, [], *cfgs())))
    assert "cleared by the day's last check" in rep
    (d / "overseer.jsonl").write_text(json.dumps(dict(time="15:55:00", status="warn", findings=[w])) + "\n")
    o = pipeline.overseer(tmp_path, DAY)
    assert o["cleared"] == [] and "cleared by" not in "\n".join(pipeline.report_lines(pipeline.review(tmp_path, DAY, [], *cfgs())))
