import json

import pandas as pd

from tradebot.analyst import research


def _state(tmp_path, latest, forward=None):
    d = tmp_path / "autolab"
    d.mkdir()
    (d / "latest.json").write_text(json.dumps(latest))
    if forward is not None:
        (d / "forward.json").write_text(json.dumps(forward))
    return tmp_path


def test_none_before_first_publish(tmp_path):
    assert research.review(tmp_path) is None
    assert research.headlines(None) == [] and research.report_lines(None) == []


def test_proposal_is_awaiting_james_and_fresh_signal_flagged(tmp_path):
    st = _state(tmp_path, {"updated": "2026-12-05", "headline": "RESEARCH: 1 idea passed.",
                           "counts": {"historic_ideas": 68, "loop_ideas": 20},
                           "proposals": [{"family": "x_short", "tier": "small", "oos_trades": 320, "oos_net": 0.012}]},
                [{"family": "y_long", "tier": "main", "near_miss": True, "backtest_net": 0.03, "closed_trades": 2,
                  "net": 0.01, "signals_on_latest_day": ["AAA"]},
                 {"family": "z_long", "tier": "main", "near_miss": False, "verdict": "FAIL"}])
    r = research.review(st, now=pd.Timestamp("2026-12-05 22:00", tz="UTC"))
    assert r["proposals"][0]["status"] == "awaiting James" and not r["stale"]
    assert [w["idea"] for w in r["forward_watch"]] == ["y_long"]
    h = research.headlines(r)
    assert h[0] == "RESEARCH: 1 idea passed."
    assert any("awaiting James" in x and "x_short" in x and "+1.20%" in x for x in h)
    assert any("y_long" in x for x in h)
    text = "\n".join(research.report_lines(r))
    assert "awaiting James" in text and "Ideas tested project-wide: 88" in text


def test_stale_loop_is_flagged(tmp_path):
    st = _state(tmp_path, {"updated": "2026-12-01", "headline": "no idea has passed yet", "proposals": []})
    r = research.review(st, now=pd.Timestamp("2026-12-08", tz="UTC"))
    assert r["stale"]
    h = research.headlines(r)
    assert h[0].startswith("RESEARCH: no idea") and any("not published" in x for x in h)
