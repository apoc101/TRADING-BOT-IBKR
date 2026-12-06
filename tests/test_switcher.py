"""Strategy switcher forward test: the research loop's on/off table plus the bot's own signals become at most
3 recorded picks a day (never orders), fixed in the pre-market pass and scored with the research simulator."""
import json

import pandas as pd

from tradebot.pipeline import registry, setups, shadow, switcher
from test_shadow import _panel

RULES = {"universe": {"excluded_symbols": ["TJX"]}}


def _row(name, tier, side, on, exp, settings=None, **kw):
    return {"strategy": name, "tier": tier, "side": side, "settings": settings or {"hold": 5}, "on": on, "expected_net": exp,
            "past_trades_in_these_conditions": 40, "own_average": 0.02, **kw}


def _switch(as_of, rows):
    return {"as_of": as_of, "conditions": {"vix": "20-30", "spy_trend": "down", "movers": "hot"}, "cell": "20-30|down|hot",
            "rule": {"switch_on_above": 0.005, "shrink_k": 30.0, "max_new_trades_a_day": 3}, "strategies": rows}


def _cand(name, tier, sym, side="short"):
    return {"strategy": name, "tier": tier, "side": side, "symbol": sym, "settings": {"hold": 5}, "easy_to_borrow": None}


def _parts(*keys):
    return [{"strategy": n, "tier": t, "side": "short", "wired": "bot", "why": None, "candidates": []} for n, t in keys]


def test_registered_at_shadow_and_outside_the_shadow_step():
    assert registry.get(switcher.NAME)["ladder"] == "shadow" and not registry.may_trade(switcher.NAME)
    assert switcher.NAME not in {p["strategy"] for p in shadow.plan()}


def test_choose_ranks_by_expected_net_one_per_stock_top_three_and_never_tjx():
    cf = {"signal_date": "2026-12-04", "parts": _parts(("a", "main"), ("b", "main"), ("c", "small"), ("off", "main")),
          "candidates": [_cand("a", "main", "X1"), _cand("a", "main", "X2"), _cand("b", "main", "X1"), _cand("b", "main", "TJX"),
                         _cand("c", "small", "X3"), _cand("c", "small", "X4"), _cand("off", "main", "X9")]}
    sw = _switch("2026-12-04", [_row("a", "main", "short", True, 0.03), _row("b", "main", "short", True, 0.08),
                                _row("c", "small", "short", True, 0.01), _row("off", "main", "short", False, 0.2),
                                _row("nohist", "main", "long", True, None)])
    s = switcher.choose(cf, sw, RULES)
    assert [(p["symbol"], p["strategy"], p["rank"]) for p in s["picks"]] == [("X1", "b", 1), ("X2", "a", 2), ("X3", "c", 3)]
    assert [k["symbol"] for k in s["skipped"]] == ["TJX"]
    assert s["picks"][0]["expected_net_pct"] == 8.0 and s["stale_conditions"] is False and s["max_new"] == 3
    assert {p["strategy"]: p["on"] for p in s["parts"]}["off"] is False


def test_research_signals_fill_parts_the_bot_cannot_compute_only_when_for_the_same_day():
    cf = {"signal_date": "2026-12-04", "parts": _parts(("a", "main")), "candidates": [_cand("a", "main", "X1")]}
    rows = [_row("a", "main", "short", True, 0.03, signals=["X1"]),
            _row("crash_odds_short", "small", "short", True, 0.05, signals=["BNAI"], borrow_flat_per_year=0.5),
            _row("squeeze_short_live_rule", "small", "short", True, 0.09, signals=None)]
    s = switcher.choose(cf, _switch("2026-12-04", rows), RULES)
    assert [(p["symbol"], p["source"]) for p in s["picks"]] == [("BNAI", "research"), ("X1", "bot")]
    assert s["picks"][0]["borrow_flat_per_year"] == 0.5 and s["agreement"] == {"parts_checked": 1, "same": 1}
    wired = {p["strategy"]: p["wired"] for p in s["parts"]}
    assert wired == {"a": "bot", "crash_odds_short": "research", "squeeze_short_live_rule": "not wired"}
    old = switcher.choose(cf, _switch("2026-12-03", rows), RULES)             # yesterday's research file
    assert [p["symbol"] for p in old["picks"]] == ["X1"] and old["stale_conditions"] is True
    assert switcher.choose(cf, None, RULES)["picks"] == []


def _nightly(tmp_path, days, gap_day):
    p, _ = _panel(days, gap_day)
    day = p["close"].index[-1]
    now = pd.Timestamp(f"{day.date()} 21:30", tz="UTC")
    s = switcher.nightly(tmp_path, now, p, build_long=lambda n, syms: p, fees=lambda syms: {},
                         calendar=lambda n: list(pd.bdate_range(day + pd.Timedelta(days=1), periods=30)))
    return s, day


def test_nightly_candidates_then_premarket_fixes_picks_once_then_scored(tmp_path, monkeypatch):
    monkeypatch.setattr(switcher, "START_FILE", tmp_path / "none.json")       # start from an empty book here
    gap = 40
    (tmp_path / "autolab").mkdir()
    table = lambda as_of: _switch(as_of, [_row("gap_hold_long", "main", "long", True, 0.04, {"g": 0.2, "hold": 20, "stop": 0.1}),
                                          _row("deadcat_short", "small", "short", True, 0.02, {"d": 0.2, "bounce": 0.2, "hold": 10, "stop": None}),
                                          _row("crash_odds_short", "main", "short", True, 0.05, {"hold": 10}, signals=[])])
    (tmp_path / "autolab" / "switch_today.json").write_text(json.dumps(table("2026-01-01")))
    s, day = _nightly(tmp_path, gap + 1, gap)
    assert s["finalized"] is False and [p["symbol"] for p in s["picks"]] == ["AAA"] and s["stale_conditions"] is True
    assert {p["strategy"]: p["wired"] for p in s["parts"]}["crash_odds_short"] == "not wired"
    assert not (tmp_path / "days").exists()                                   # nothing recorded until the pre-market pass
    assert _nightly(tmp_path, gap + 1, gap)[0] is None                        # second run the same night

    (tmp_path / "autolab" / "switch_today.json").write_text(json.dumps(table(str(day.date()))))     # the 22:00 research round
    nxt = (day + pd.offsets.BDay(1)).date()
    assert switcher.finalize(tmp_path, pd.Timestamp(f"{day.date()} 22:00", tz="UTC")) is None        # still the signal day
    f = switcher.finalize(tmp_path, pd.Timestamp(f"{nxt} 14:01", tz="UTC"))
    assert f["finalized"] is True and f["entry_date"] == str(nxt) and f["stale_conditions"] is False
    rec = [r for r in setups.read(tmp_path / "days" / str(nxt)) if r["strategy"] == switcher.NAME]
    assert len(rec) == 1 and rec[0]["symbol"] == "AAA" and rec[0]["evidence"]["part"] == "gap_hold_long"
    assert rec[0]["evidence"]["expected_net_pct"] == 4.0
    assert switcher.finalize(tmp_path, pd.Timestamp(f"{nxt} 14:16", tz="UTC")) is None               # only once
    led = pd.read_csv(tmp_path / "shadow" / "switch_setups.csv")
    assert len(led) == 1 and led["status"][0] == "open"

    s2, _ = _nightly(tmp_path, gap + 4, gap)                                  # three sessions in: still open, marked to the close
    b = s2["book"][0]
    assert b["symbol"] == "AAA" and b["sessions_held"] == 3 and b["sessions_left"] == 17 and b["open_pct"] > 0
    s3, _ = _nightly(tmp_path, gap + 22, gap)                                 # holding period over
    r = s3["record"]
    assert r["closed"] == 1 and r["new_closed"] == 1 and r["net_pct"] > 5 and s3["book"] == []
    assert r["by_part"][0]["name"] == "gap_hold_long"


def test_old_candidates_are_never_filled_in_later(tmp_path, monkeypatch):
    monkeypatch.setattr(switcher, "START_FILE", tmp_path / "none.json")
    (tmp_path / "shadow").mkdir()
    (tmp_path / "shadow" / "switch_candidates.json").write_text(json.dumps(
        {"signal_date": "2026-11-20", "candidates": [_cand("a", "main", "X1")], "parts": _parts(("a", "main"))}))
    assert switcher.finalize(tmp_path, pd.Timestamp("2026-12-07 14:01", tz="UTC")) is None


def test_record_starts_from_the_book_held_on_4_dec():
    b = switcher.starting_book()
    assert len(b) == 27 and set(b["source"]) == {"start"} and set(b["status"]) == {"open"}
    assert (b["side"] == "short").sum() == 8 and "TJX" not in set(b["symbol"])
    sa = b[b["symbol"] == "SA"]
    assert set(sa["side"]) == {"buy", "short"}                                # the research book holds SA both ways; kept as it is


def test_capped_account_starts_with_five_and_passes_over_picks_when_full(tmp_path):
    (tmp_path / "autolab").mkdir()
    (tmp_path / "shadow").mkdir()
    led = switcher.starting_book()
    assert led["account"].sum() == 5
    book = [{"symbol": r["symbol"], "account": bool(r["account"]), "stake_gbp": r["stake_gbp"], "open_pct": 0.0} for _, r in led.iterrows()]
    a = switcher.account(led, book, "2026-12-07")
    assert a["open"] == 5 and a["max_open"] == 5 and a["paid_in_gbp"] == 13750
    assert round(a["value_gbp"] + 458.31, 2) == 23249                         # the starting value less the open marks, set to zero here
    assert switcher.account(led, book, "2027-01-04")["paid_in_gbp"] == 14000  # the monthly £250
    # Monday: one signal, but all five slots are full, so it joins the full record only
    (tmp_path / "shadow" / "switch.json").write_text(json.dumps({"book": book, "book_as_of": "2026-12-04"}))
    (tmp_path / "shadow" / "switch_candidates.json").write_text(json.dumps({"signal_date": "2026-12-04", "candidates": [], "parts": []}))
    (tmp_path / "autolab" / "switch_today.json").write_text(json.dumps(_switch("2026-12-04", [
        _row("crash_odds_short", "small", "short", True, 0.0342, {"hold": 10}, signals=["BNAI"], borrow_flat_per_year=0.5)])))
    f = switcher.finalize(tmp_path, pd.Timestamp("2026-12-07 14:01", tz="UTC"))
    assert [(p["symbol"], p["account"], p["account_why"]) for p in f["picks"]] == [("BNAI", False, "all 5 slots are full")]
    assert f["account"]["open"] == 5 and f["account"]["passed_over"][0]["symbol"] == "BNAI"
    led2 = pd.read_csv(tmp_path / "shadow" / "switch_setups.csv")
    assert len(led2) == 28 and led2.iloc[-1]["borrow_per_year"] == 0.5 and not led2.iloc[-1]["account"]
