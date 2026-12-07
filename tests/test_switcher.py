"""Strategy switcher forward test: the research loop's on/off table plus the bot's own signals become at most
3 recorded picks a day (never orders), fixed in the pre-market pass and scored with the research simulator."""
import json

import numpy as np
import pandas as pd
import pytest

from tradebot.analyst import feeds
from tradebot.pipeline import registry, setups, shadow, switcher
from test_shadow import _panel

RULES = {"universe": {"excluded_symbols": ["TJX"]}}


def _row(name, tier, side, on, exp, settings=None, **kw):
    return {"strategy": name, "tier": tier, "side": side, "settings": settings or {"hold": 5}, "on": on, "expected_net": exp,
            "past_trades_in_these_conditions": 40, "own_average": 0.02, **kw}


def _switch(as_of, rows):
    return {"as_of": as_of, "conditions": {"vix": "20-30", "spy_trend": "down", "movers": "hot"}, "cell": "20-30|down|hot",
            "rule": {"switch_on_above": 0.005, "shrink_k": 30.0, "max_new_trades_a_day": 3}, "strategies": rows}


@pytest.fixture
def carried(tmp_path, monkeypatch):
    """The start file with the five positions carried into the account (the option James did not pick: he chose to
    start the account empty on 6 Dec 2026; the code path stays supported)."""
    d = json.loads(switcher.START_FILE.read_text())
    d["account"]["carry_in"] = True
    f = tmp_path / "start_carried.json"
    f.write_text(json.dumps(d))
    monkeypatch.setattr(switcher, "START_FILE", f)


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


def _book(led, open_pct=None):
    """An open book as the nightly step would write it, every position at `open_pct` (default: where it stood on 4 Dec)."""
    out = []
    for _, r in led.iterrows():
        o = open_pct if open_pct is not None else (r["start_open_pct"] if pd.notna(r["start_open_pct"]) else 0.0)
        b = {"symbol": r["symbol"], "side": r["side"], "part": r["part"], "tier": r["tier"], "account": bool(r["account"]),
             "stake_gbp": r["stake_gbp"], "open_pct": o}
        if b["account"]:
            b["acct_pct"] = round(switcher._acct_pct(r["side"], o, r["start_open_pct"]), 2)
        out.append(b)
    return out


def test_account_starts_at_two_thousand_with_five_carried_in_and_passes_over_picks_when_full(tmp_path, carried):
    (tmp_path / "autolab").mkdir()
    (tmp_path / "shadow").mkdir()
    led = switcher.starting_book()
    mine = led[led["account"].astype(bool)]
    assert sorted(mine["symbol"]) == ["FLXS", "JJSF", "MD", "NOMD", "SA"] and set(mine["stake_gbp"]) == {100}
    assert mine.set_index("symbol").loc["SA", "side"] == "short"              # the short leg of SA, not the long one
    a = switcher.account(led, _book(led), "2026-12-07")
    assert a["value_gbp"] == 2000 and a["paid_in_gbp"] == 2000 and a["since_start_gbp"] == 0 and a["open"] == 5
    assert switcher.account(led, _book(led), "2026-12-31")["paid_in_gbp"] == 2000          # no £250 yet
    jan = switcher.account(led, _book(led), "2027-01-04")
    assert jan["paid_in_gbp"] == 2250 and jan["value_gbp"] == 2250                         # first deposit in January
    assert switcher.account(led, _book(led), "2027-02-01")["paid_in_gbp"] == 2500
    # Monday: one signal, but all five slots are full, so it joins the full record only
    (tmp_path / "shadow" / "switch.json").write_text(json.dumps({"book": _book(led), "book_as_of": "2026-12-04"}))
    (tmp_path / "shadow" / "switch_candidates.json").write_text(json.dumps({"signal_date": "2026-12-04", "candidates": [], "parts": []}))
    (tmp_path / "autolab" / "switch_today.json").write_text(json.dumps(_switch("2026-12-04", [
        _row("crash_odds_short", "small", "short", True, 0.0342, {"hold": 10}, signals=["BNAI"], borrow_flat_per_year=0.5)])))
    f = switcher.finalize(tmp_path, pd.Timestamp("2026-12-07 14:01", tz="UTC"))
    assert [(p["symbol"], p["account"], p["account_why"]) for p in f["picks"]] == [("BNAI", False, "all 5 slots are full")]
    assert f["account"]["open"] == 5 and f["account"]["value_gbp"] == 2000 and f["account"]["passed_over"][0]["symbol"] == "BNAI"
    led2 = pd.read_csv(tmp_path / "shadow" / "switch_setups.csv")
    assert len(led2) == 28 and led2.iloc[-1]["borrow_per_year"] == 0.5 and not led2.iloc[-1]["account"]


def test_carried_in_positions_count_from_the_4_dec_close_not_from_entry(carried):
    # FLXS long stood at -9.4% on 4 Dec. Back to its entry price = +10.4% since 4 Dec on a £100 stake.
    assert round(switcher._acct_pct("buy", 0.0, -9.4), 2) == 10.38
    # SA short stood at -10.88% (price up 10.88%). If the price falls back to entry the short made 9.81% since 4 Dec.
    assert round(switcher._acct_pct("short", 0.0, -10.88), 2) == 9.81
    assert switcher._acct_pct("buy", 5.0, None) == 5.0 and switcher._acct_pct("buy", None, 1.0) is None
    led = switcher.starting_book()
    a = switcher.account(led, _book(led, open_pct=0.0), "2026-12-08")          # every position back at its entry price
    want = sum(100 * switcher._acct_pct(r["side"], 0.0, r["start_open_pct"]) / 100 for _, r in led[led["account"].astype(bool)].iterrows())
    assert abs(a["since_start_gbp"] - want) < 0.02 and abs(a["value_gbp"] - 2000 - want) < 0.02
    # closed: the account books the move since 4 Dec, less the trade's costs
    i = led.index[(led["symbol"] == "FLXS")][0]
    led.loc[i, ["status", "gross_pct", "net_pct"]] = ["closed", 0.0, -0.3]
    c = switcher.account(led, [], "2026-12-30")
    assert abs(c["since_start_gbp"] - (10.375 - 0.3)) < 0.01 and c["open"] == 0 and c["closed"] == 1


def test_start_file_is_reapplied_to_a_ledger_written_before_a_correction(tmp_path, carried):
    (tmp_path / "shadow").mkdir()
    old = switcher.starting_book()
    old["account"] = old["symbol"].isin(["ABX", "SMMT", "NOMD", "MD"]) | ((old["symbol"] == "SA") & (old["side"] == "short"))
    old["stake_gbp"] = old["account"].map({True: 1112.0, False: None})
    old["start_open_pct"] = None
    old.drop(columns=["start_open_pct"]).to_csv(tmp_path / "shadow" / "switch_setups.csv", index=False)     # the first run's file
    led = switcher._ledger(tmp_path)
    mine = led[led["account"].map(switcher._is_acct)]
    assert sorted(mine["symbol"]) == ["FLXS", "JJSF", "MD", "NOMD", "SA"] and set(mine["stake_gbp"]) == {100}
    assert mine["start_open_pct"].notna().all() and led[~led["account"].map(switcher._is_acct)]["stake_gbp"].isna().all()
    book = switcher._sync_book([{"symbol": "ABX", "side": "short", "part": "deadcat_short", "tier": "small", "account": True,
                                 "stake_gbp": 1119, "open_pct": 3.4},
                                {"symbol": "FLXS", "side": "buy", "part": "buyback_shrink_long", "tier": "small", "account": False,
                                 "stake_gbp": None, "open_pct": -9.4}], led)
    assert book[0]["account"] is False and book[0]["stake_gbp"] is None
    assert book[1]["account"] is True and book[1]["stake_gbp"] == 100 and book[1]["acct_pct"] == 0.0


def test_account_can_start_empty(tmp_path, monkeypatch):
    d = json.loads(switcher.START_FILE.read_text())
    assert d["account"]["carry_in"] is False                 # James, 6 Dec 2026: the account starts empty
    d["account"]["carry_in"] = False
    f = tmp_path / "start.json"
    f.write_text(json.dumps(d))
    monkeypatch.setattr(switcher, "START_FILE", f)
    led = switcher.starting_book()
    assert len(led) == 27 and not led["account"].astype(bool).any()
    a = switcher.account(led, _book(led), "2026-12-07")
    assert a["open"] == 0 and a["value_gbp"] == 2000 and a["carried_in"] == 0


def test_source_runs_on_the_python_github_uses():
    """The workflows run Python 3.11. Newer syntax (such as quotes nested inside an f-string) breaks them silently:
    the dashboard and the reviewer catch the import error and just drop the section."""
    import shutil
    import subprocess
    from pathlib import Path
    py = shutil.which("python3.11")
    if py is None:
        import pytest
        pytest.skip("python3.11 is not installed here")
    root = Path(switcher.__file__).resolve().parents[3]
    files = [str(p) for d in ("src", "research/autolab") for p in (root / d).rglob("*.py")]
    r = subprocess.run([py, "-m", "py_compile", *files], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]


# ---- from the independent review of 6 Dec 2026 ----
def _flat(days, start="2026-09-01"):
    idx = pd.bdate_range(start, periods=days)
    syms = [f"S{i:02d}" for i in range(29)] + ["AAA"]
    c = pd.DataFrame(50.0, index=idx, columns=syms)
    return {"open": c.copy(), "high": c * 1.01, "low": c * 0.99, "close": c.copy(), "volume": pd.DataFrame(1e6, index=idx, columns=syms),
            "rclose": c.copy()}


def test_first_run_from_the_starting_book_can_close_a_position(tmp_path):
    """On pandas 3 writing the scoring date into an all-empty (float) column raised, and every later night too."""
    led = switcher.starting_book()
    assert led["scored_on"].dtype == object and led["cell"].dtype == object
    p = _flat(70, "2026-09-01")
    p["close"].columns = p["open"].columns = p["high"].columns = p["low"].columns = p["volume"].columns = p["rclose"].columns = \
        ["FROG", "AAOI"] + list(p["close"].columns[2:])
    mkt = shadow.market(p, set())
    led = led[led["symbol"].isin(["FROG", "AAOI"])].copy()
    led["signal_date"] = str(mkt.dates[10].date())               # long enough ago that both holding periods are over
    out, book = switcher.score(mkt, led)
    assert set(out["status"]) == {"closed"} and book == [] and out["scored_on"].notna().all()


def test_picks_are_fixed_only_on_the_session_after_the_signal(tmp_path, monkeypatch):
    monkeypatch.setattr(switcher, "START_FILE", tmp_path / "none.json")
    (tmp_path / "shadow").mkdir()
    (tmp_path / "autolab").mkdir()
    (tmp_path / "autolab" / "switch_today.json").write_text(json.dumps(_switch("2026-12-08", [_row("a", "main", "short", True, 0.03)])))
    (tmp_path / "shadow" / "switch_candidates.json").write_text(json.dumps(
        {"signal_date": "2026-12-08", "for_session": "2026-12-09", "candidates": [_cand("a", "main", "X1")], "parts": _parts(("a", "main"))}))
    assert switcher.finalize(tmp_path, pd.Timestamp("2026-12-10 14:05", tz="UTC")) is None        # Wednesday was missed: no back-fill
    f = switcher.finalize(tmp_path, pd.Timestamp("2026-12-09 14:05", tz="UTC"))
    assert [p["symbol"] for p in f["picks"]] == ["X1"]


def test_stop_hit_on_the_latest_bar_closes_the_position_that_night(monkeypatch, tmp_path):
    monkeypatch.setattr(switcher, "START_FILE", tmp_path / "none.json")
    p = _flat(45)
    d = p["close"].index
    p["low"].loc[d[-1], "AAA"] = 40.0                            # 20% below the entry on the latest bar; the close recovers
    mkt = shadow.market(p, set())
    led = pd.DataFrame([{"signal_date": str(d[-4].date()), "symbol": "AAA", "side": "buy", "part": "gap_hold_long", "tier": "main",
                         "params": json.dumps({"g": 0.2, "hold": 20, "stop": 0.1}), "expected_net_pct": 4.0, "source": "bot",
                         "status": "open", "account": True, "stake_gbp": 100.0}]).reindex(columns=switcher.COLS).astype(
                             {c: object for c in switcher.TEXT_COLS})
    out, book = switcher.score(mkt, led)
    assert out["status"][0] == "closed" and book == [] and round(float(out["gross_pct"][0])) == -10
    p2 = _flat(45)                                               # same position, no stop hit: still open
    out2, book2 = switcher.score(shadow.market(p2, set()), led)
    assert out2["status"][0] == "open" and book2[0]["sessions_held"] == 3


def test_kept_signals_are_remembered_so_a_stock_is_not_re_entered_inside_its_hold(tmp_path, monkeypatch):
    """A stored record, not a nightly recompute: the gap day is a kept signal, and a second signal inside the
    20-session hold is dropped even though the recorded one is the only history the bot is given."""
    gap = 40
    p, _ = _panel(gap + 6, gap)
    d = p["close"].index
    mkt = shadow.market(switcher.with_future(p, list(pd.bdate_range(d[-1] + pd.Timedelta(days=1), periods=30))), set())
    sw = _switch(str(d[-1].date()), [_row("gap_hold_long", "main", "long", True, 0.04, {"g": 0.2, "hold": 20, "stop": 0.1})])
    fam = shadow.family("autolab", "gap_hold_long")
    real = fam.sig

    def always(m, tier, pp):                                     # AAA signals again on the latest session
        s = real(m, tier, pp).copy()
        s[len(d) - 1, list(m.cols).index("AAA")] = True
        return s
    monkeypatch.setattr(fam, "sig", always)
    c1, parts, chain = switcher.candidates(mkt, len(d) - 1, sw, None, {})
    assert c1 == [] and chain["gap_hold_long|main"]["AAA"] == str(d[gap].date())           # started from history: busy
    c2, _, chain2 = switcher.candidates(mkt, len(d) - 1, sw, None, {"gap_hold_long|main": {"AAA": str(d[gap - 30].date())}})
    assert [c["symbol"] for c in c2] == ["AAA"] and chain2["gap_hold_long|main"]["AAA"] == str(d[-1].date())   # hold long over: kept


def test_a_night_with_a_failed_strategy_is_redone_until_picks_are_fixed(tmp_path, monkeypatch):
    monkeypatch.setattr(switcher, "START_FILE", tmp_path / "none.json")
    (tmp_path / "shadow").mkdir()
    cf = {"signal_date": "2026-12-08", "candidates": [], "parts": [{"strategy": "a", "tier": "main", "wired": "error", "why": "TimeoutError"}]}
    (tmp_path / "shadow" / "switch_candidates.json").write_text(json.dumps(cf))
    assert switcher._session_done(tmp_path, "2026-12-08") is False                         # redo it
    (tmp_path / "shadow" / "switch.json").write_text(json.dumps({"finalized": True, "signal_date": "2026-12-08"}))
    assert switcher._session_done(tmp_path, "2026-12-08") is True                          # picks already fixed
    cf["parts"][0]["wired"] = "bot"
    (tmp_path / "shadow" / "switch.json").unlink()
    (tmp_path / "shadow" / "switch_candidates.json").write_text(json.dumps(cf))
    assert switcher._session_done(tmp_path, "2026-12-08") is False     # made by older code that computed fewer parts: redo
    cf["version"] = switcher.CAND_VERSION
    (tmp_path / "shadow" / "switch_candidates.json").write_text(json.dumps(cf))
    assert switcher._session_done(tmp_path, "2026-12-08") is True and switcher._session_done(tmp_path, "2026-12-09") is False


def test_start_file_corrects_the_hold_of_a_stored_starting_row(tmp_path):
    (tmp_path / "shadow").mkdir()
    old = switcher.starting_book()
    i = old.index[old["symbol"] == "CARS"][0]
    old.at[i, "params"] = json.dumps({"hold": 20, "stop": None})
    old.to_csv(tmp_path / "shadow" / "switch_setups.csv", index=False)
    led = switcher._ledger(tmp_path)
    assert json.loads(led.loc[led["symbol"] == "CARS", "params"].iloc[0])["hold"] == 40


def test_account_charges_fees_at_its_real_stake(tmp_path):
    """IBKR's $0.35 minimum per order: about 0.6% a round trip at £100, against 0.17% at the tested $500."""
    p = _flat(45)
    mkt = shadow.market(p, set())
    d = p["close"].index
    led = pd.DataFrame([{"signal_date": str(d[5].date()), "symbol": "AAA", "side": "buy", "part": "gap_hold_long", "tier": "main",
                         "params": json.dumps({"g": 0.2, "hold": 20, "stop": None}), "expected_net_pct": 4.0, "source": "bot",
                         "status": "open", "account": True, "stake_gbp": 100.0}]).reindex(columns=switcher.COLS).astype(
                             {c: object for c in switcher.TEXT_COLS})
    out, _ = switcher.score(mkt, led)
    extra = float(out["fee_extra_pct"][0])
    assert out["status"][0] == "closed" and 0.3 < extra < 0.6                      # about 0.6% at £100 less 0.17% already charged
    a = switcher.account(out, [], "2026-12-08")
    assert abs(a["since_start_gbp"] - 100 * (float(out["net_pct"][0]) - extra) / 100) < 0.01


def test_scanner_opportunities_list_picks_then_spare_signals_then_the_watch_list():
    cf = {"signal_date": "2026-12-04", "parts": _parts(("a", "main"), ("off", "main")), "near_close": {"N1": 12.5},
          "candidates": [dict(_cand("a", "main", s), close=10.0) for s in ("X1", "X2", "X3", "X4")]}
    rows = [dict(_row("a", "main", "short", True, 0.03), near=["N2", "X1", "TJX"]),
            dict(_row("b", "main", "long", True, 0.08), near=["N1"]),
            dict(_row("off", "main", "short", False, 0.2), near=["N9"]),
            dict(_row("wide", "main", "short", True, 0.05), near=[f"W{i}" for i in range(switcher.NEAR_WIDE)])]
    s = switcher.choose(cf, _switch("2026-12-04", rows), RULES)
    got = [(o["symbol"], o["stage"], o["rank"]) for o in s["opportunities"]]
    assert got == [("X1", "pick", 1), ("X2", "pick", 2), ("X3", "pick", 3), ("X4", "signal", None),
                   ("N1", "near", None), ("N2", "near", None)]          # a part that is off, TJX, a held signal: never listed
    near = {o["symbol"]: o for o in s["opportunities"] if o["stage"] == "near"}
    assert near["N1"]["side"] == "buy" and near["N1"]["close"] == 12.5 and near["N2"]["side"] == "short"
    parts = {p["strategy"]: p for p in s["parts"]}
    assert parts["wide"]["near_wide"] is True and parts["wide"]["near"] is None      # a cut-off list of everything is dropped
    assert [p["symbol"] for p in s["picks"]] == ["X1", "X2", "X3"]                    # the watch list never becomes a pick
    stale = switcher.choose(cf, _switch("2026-12-03", rows), RULES)                   # an older research file: no watch list
    assert all(o["stage"] != "near" for o in stale["opportunities"])


def test_near_closes_reads_the_last_close_and_skips_unknown_or_wide_lists():
    class M:
        cols, T = ["AAA", "BBB"], 2
        c = np.array([[1.0, 2.0], [3.0, np.nan]])
    sw = {"strategies": [{"near": ["AAA", "BBB", "ZZZ"]}, {"near": None}, {"near": [str(i) for i in range(switcher.NEAR_WIDE)]}]}
    assert switcher.near_closes(M, sw) == {"AAA": 3.0}
    assert switcher.near_closes(M, {"strategies": [{"signals": ["AAA"], "near": None}]}) == {"AAA": 3.0}


class _Alp:
    def __init__(self, trades, quotes=None, assets=None):
        self.t, self.q, self.a = trades, quotes or {}, assets or {}

    def latest(self, symbols):
        return {s: self.q[s] for s in symbols if s in self.q}, {s: self.t[s] for s in symbols if s in self.t}

    def asset(self, symbol):
        return self.a[symbol]


def _finalized(tmp_path, day="2026-12-07"):
    (tmp_path / "shadow").mkdir(exist_ok=True)
    ops = [{"symbol": "S1", "side": "short", "strategy": "a", "tier": "main", "expected_net_pct": 4.0, "close": 10.0, "stage": "pick", "rank": 1},
           {"symbol": "L1", "side": "buy", "strategy": "b", "tier": "main", "expected_net_pct": 3.0, "close": 50.0, "stage": "pick", "rank": 2},
           {"symbol": "S2", "side": "short", "strategy": "a", "tier": "main", "expected_net_pct": 2.0, "close": 20.0, "stage": "signal", "rank": None},
           {"symbol": "NQ", "side": "buy", "strategy": "b", "tier": "main", "expected_net_pct": 1.0, "close": 5.0, "stage": "signal", "rank": None},
           {"symbol": "W1", "side": "buy", "strategy": "b", "tier": "main", "expected_net_pct": 9.0, "close": 5.0, "stage": "near", "rank": None}]
    (tmp_path / "shadow" / "switch.json").write_text(json.dumps({"finalized": True, "entry_date": day, "opportunities": ops}))


def test_recheck_logs_every_candidate_against_the_live_price_with_both_adjusted_ranks(tmp_path):
    _finalized(tmp_path)
    now = pd.Timestamp("2026-12-07 09:47", tz="America/New_York")
    alp = _Alp(trades={"S1": {"p": 9.0, "t": "2026-12-07T14:45:00Z"}, "L1": {"p": 49.0, "t": "2026-12-07T14:46:00Z"},
                       "S2": {"p": 22.0, "t": "2026-12-07T14:46:30Z"}},
               quotes={"NQ": {"bp": 5.4, "ap": 5.6, "t": "2026-12-07T14:46:00Z"}},
               assets={"S1": {"shortable": True, "easy_to_borrow": False, "tradable": True}})      # S2: the lookup fails
    rows = switcher.recheck(tmp_path, now, alp, "scan", 0, halts={"S2": "2026-12-07T14:40:00Z"})
    r = {x["symbol"]: x for x in rows}
    assert list(r) == ["S1", "L1", "S2", "NQ"]                                 # the watch list is not a candidate
    assert r["S1"]["move_pct"] == 10.0 and r["L1"]["move_pct"] == -2.0         # a short that fell 10% moved in its favour
    assert r["S2"]["move_pct"] == -10.0 and r["NQ"]["move_pct"] == 10.0 and r["NQ"]["live"] == 5.5      # quote middle
    assert [r[k]["score_minus"] for k in r] == [-6.0, 5.0, 12.0, -9.0] and [r[k]["rank_minus"] for k in r] == [3, 2, 1, 4]
    assert [r[k]["score_plus"] for k in r] == [14.0, 1.0, -8.0, 11.0] and [r[k]["rank_plus"] for k in r] == [1, 3, 4, 2]
    assert [r[k]["rank_v1"] for k in r] == [1, 2, 3, 4] and r["S1"]["live_age_min"] == 2.0
    assert r["S1"]["easy_to_borrow"] is False and r["S1"]["shortable"] is True and r["S2"]["shortable"] is None
    assert r["L1"]["shortable"] is None and r["S2"]["halt_min_ago"] == 7.0 and r["S1"]["halt_min_ago"] is None
    switcher.recheck(tmp_path, now + pd.Timedelta(minutes=15), alp, "scan", 1)                  # the next pass appends
    log = pd.read_csv(tmp_path / "shadow" / "switch_intraday.csv")
    assert list(log.columns) == switcher.RECHECK_COLS and len(log) == 8 and list(log["at"].unique()) == ["09:47", "10:02"]


def test_recheck_only_on_the_entry_day_and_never_guesses_a_missing_price(tmp_path):
    _finalized(tmp_path)
    alp = _Alp(trades={})
    assert switcher.recheck(tmp_path, pd.Timestamp("2026-12-08 10:00", tz="America/New_York"), alp) == []    # another day
    rows = switcher.recheck(tmp_path, pd.Timestamp("2026-12-07 10:00", tz="America/New_York"), alp)
    assert all(x["live"] is None and x["move_pct"] is None and x["score_minus"] is None for x in rows)
    assert [x["rank_minus"] for x in rows] == [1, 2, 3, 4]                     # no prices: the version 1 order stands
    (tmp_path / "shadow" / "switch.json").write_text(json.dumps({"finalized": False, "entry_date": "2026-12-07"}))
    assert switcher.recheck(tmp_path, pd.Timestamp("2026-12-07 10:15", tz="America/New_York"), alp) == []    # not fixed yet


# ---------- borrow evidence, the account's skip rule, and the kept history (pre-Monday audit, 6 Dec 2026) ----------
def _short_day(tmp_path, monkeypatch, require, table, start_extra=None):
    """Candidates for three research-only short picks, ready for the pre-market step on 7 Dec."""
    d = json.loads(switcher.START_FILE.read_text())
    d["account"].update(carry_in=False, require_borrow=require, **(start_extra or {}))
    f = tmp_path / "start.json"
    f.write_text(json.dumps(d))
    monkeypatch.setattr(switcher, "START_FILE", f)
    (tmp_path / "autolab").mkdir()
    (tmp_path / "shadow").mkdir()
    sw = _switch("2026-12-04", [_row("crash_odds_short", "small", "short", True, 0.05, {"hold": 10, "stop": None},
                                     signals=["NOLEND", "LEND", "UNKNOWN"], borrow_flat_per_year=0.5)])
    (tmp_path / "autolab" / "switch_today.json").write_text(json.dumps(sw))
    (tmp_path / "shadow" / "switch_candidates.json").write_text(json.dumps(
        {"signal_date": "2026-12-04", "for_session": "2026-12-07", "candidates": [], "parts": []}))
    if table is not None:
        (tmp_path / "shadow" / "switch_borrow.json").write_text(json.dumps(table))
    alp = _Alp({}, assets={"NOLEND": {"shortable": False, "easy_to_borrow": False}, "LEND": {"shortable": True, "easy_to_borrow": True}})
    return switcher.finalize(tmp_path, pd.Timestamp("2026-12-07 14:01", tz="UTC"), alp)


TABLE = {"as_of": "2026-12-05", "ibkr": {"NOLEND": None, "LEND": [12.5, 40000]}}


def test_account_skips_a_short_ibkr_cannot_lend_and_says_so(tmp_path, monkeypatch):
    f = _short_day(tmp_path, monkeypatch, True, TABLE)
    by = {p["symbol"]: p for p in f["picks"]}
    assert set(by) == {"NOLEND", "LEND", "UNKNOWN"}                           # still a pick in the all-signals record
    assert by["NOLEND"]["account"] is False and "no shares" in by["NOLEND"]["account_why"]
    assert by["NOLEND"]["borrowable"] is False and by["NOLEND"]["ibkr_available"] == 0 and by["NOLEND"]["shortable"] is False
    assert by["LEND"]["account"] is True and by["LEND"]["borrowable"] is True and by["LEND"]["ibkr_available"] == 40000
    assert by["LEND"]["ibkr_fee_pct"] == 12.5 and by["LEND"]["shortable"] is True
    assert by["UNKNOWN"]["account"] is True and by["UNKNOWN"]["borrowable"] is None     # not known is never treated as "no"
    assert f["account"]["open"] == 2 and f["borrow_as_of"] == "2026-12-05"
    skipped = [x for x in f["account"]["passed_over"] if x["symbol"] == "NOLEND"]
    assert skipped and "no shares" in skipped[0]["why"]
    led = pd.read_csv(tmp_path / "shadow" / "switch_setups.csv").set_index("symbol")
    assert str(led.loc["NOLEND", "borrowable"]) == "False" and "no shares" in led.loc["NOLEND", "account_why"]
    assert str(led.loc["NOLEND", "account"]) == "False" and led.loc["LEND", "ibkr_available"] == 40000
    rec = {r["symbol"]: r["evidence"] for r in setups.read(tmp_path / "days" / "2026-12-07")}
    assert rec["NOLEND"]["borrowable"] is False and rec["NOLEND"]["account"] is False and "no shares" in rec["NOLEND"]["account_why"]
    assert {r["borrowable"]: r["picks"] for r in f["record"]["new_shorts_by_borrow"]} == {"no": 1, "yes": 1, "unknown": 1}
    # the ledger survives a reload with the new columns in place
    again = switcher._ledger(tmp_path)
    assert list(again.columns) == switcher.COLS and int((again["source"] != "start").sum()) == 3


def test_skip_rule_can_be_switched_off_and_a_missing_list_skips_nothing(tmp_path, monkeypatch):
    f = _short_day(tmp_path, monkeypatch, False, TABLE)
    assert all(p["account"] for p in f["picks"]) and {p["symbol"]: p["borrowable"] for p in f["picks"]}["NOLEND"] is False
    t2 = tmp_path / "second"
    t2.mkdir()
    f2 = _short_day(t2, monkeypatch, True, None)                               # no lending list stored: nothing is known
    assert all(p["account"] for p in f2["picks"]) and all(p["borrowable"] is None for p in f2["picks"])


def test_each_days_decision_is_kept_as_it_stood(tmp_path, monkeypatch):
    f = _short_day(tmp_path, monkeypatch, True, TABLE)
    day = json.loads((tmp_path / "shadow" / "switch_days" / "2026-12-07.json").read_text())
    assert day["entry_date"] == "2026-12-07" and day["cell"] == "20-30|down|hot" and len(day["picks"]) == 3
    assert day["parts"][0]["strategy"] == "crash_odds_short" and day["parts"][0]["on"] is True and day["parts"][0]["expected_net_pct"] == 5.0
    assert day["account"]["open"] == f["account"]["open"]


def test_borrow_evidence_never_guesses():
    assert switcher.borrow_evidence("X", {})["borrowable"] is None
    assert switcher.borrow_evidence("X", {"ibkr": {"X": [3.0, 0]}})["borrowable"] is False
    assert switcher.borrow_evidence("X", {"ibkr": {"X": [None, 500]}})["borrowable"] is True

    class Down:
        def asset(self, s):
            raise RuntimeError("broker down")
    assert switcher.borrow_evidence("X", {}, Down())["shortable"] is None


def test_nightly_stores_the_lending_list_and_one_equity_row_per_session(tmp_path, monkeypatch):
    monkeypatch.setattr(switcher, "START_FILE", switcher.START_FILE)          # the real start file: £2,000, empty
    (tmp_path / "autolab").mkdir()
    (tmp_path / "autolab" / "switch_today.json").write_text(json.dumps(_switch("2026-01-01", [
        _row("gap_hold_long", "main", "long", True, 0.04, {"g": 0.2, "hold": 20, "stop": 0.1})])))
    p, _ = _panel(41, 40)
    day = p["close"].index[-1]
    run = lambda: switcher.nightly(tmp_path, pd.Timestamp(f"{day.date()} 21:30", tz="UTC"), p, build_long=lambda n, s: p,
                                   fees=lambda s: {}, calendar=lambda n: list(pd.bdate_range(day + pd.Timedelta(days=1), periods=30)),
                                   lending=lambda syms: {"as_of": "x", "ibkr": {s: None for s in syms}})
    assert run() is not None
    assert set(json.loads((tmp_path / "shadow" / "switch_borrow.json").read_text())["ibkr"]) >= {"AAA"}
    eq = pd.read_csv(tmp_path / "shadow" / "switch_equity.csv", dtype={"date": str})
    assert list(eq.columns) == switcher.EQUITY_COLS and len(eq) == 1 and eq["date"][0] == str(day.date())
    assert eq["value_gbp"][0] > 0 and eq["paid_in_gbp"][0] == 2000
    switcher._equity(tmp_path, str(day.date()), {"account": {"value_gbp": 2100.0, "paid_in_gbp": 2000, "since_start_gbp": 100.0,
                                                               "open": 1, "closed": 0}, "record": {}})
    eq = pd.read_csv(tmp_path / "shadow" / "switch_equity.csv", dtype={"date": str})
    assert len(eq) == 1 and eq["value_gbp"][0] == 2100.0                      # a rerun replaces the session's row


# ---------- late picks, stand-ins for skipped shorts, the overseer's check (6 Dec 2026, after the audit) ----------
def _sub_day(tmp_path, monkeypatch, late=False):
    d = json.loads(switcher.START_FILE.read_text())
    d["account"].update(carry_in=False, require_borrow=True)
    f = tmp_path / "start.json"
    f.write_text(json.dumps(d))
    monkeypatch.setattr(switcher, "START_FILE", f)
    (tmp_path / "autolab").mkdir()
    (tmp_path / "shadow").mkdir()
    sw = _switch("2026-12-04", [
        _row("crash_odds_short", "small", "short", True, 0.05, {"hold": 10, "stop": None}, signals=["NOLEND", "A2", "A3"]),
        _row("crash_odds_short", "main", "short", True, 0.03, {"hold": 10, "stop": None}, signals=["NOLEND2", "SPARE"])])
    (tmp_path / "autolab" / "switch_today.json").write_text(json.dumps(sw))
    (tmp_path / "shadow" / "switch_candidates.json").write_text(json.dumps(
        {"signal_date": "2026-12-04", "for_session": "2026-12-07", "candidates": [], "parts": []}))
    (tmp_path / "shadow" / "switch_borrow.json").write_text(json.dumps(
        {"as_of": "2026-12-05", "ibkr": {"NOLEND": None, "NOLEND2": None, "A2": [1.0, 5000], "A3": [1.0, 5000], "SPARE": [2.0, 900]}}))
    return switcher.finalize(tmp_path, pd.Timestamp("2026-12-07 14:31" if late else "2026-12-07 14:01", tz="UTC"), late=late)


def test_next_signal_stands_in_for_a_short_the_account_skipped(tmp_path, monkeypatch):
    f = _sub_day(tmp_path, monkeypatch)
    by = {p["symbol"]: p for p in f["picks"]}
    # research rule's top three: A2, A3, NOLEND (same expected, by name). NOLEND has no borrow; the next spare signal
    # is NOLEND2 (no borrow either, passed by), then SPARE, which stands in for the account only.
    assert [p["symbol"] for p in f["picks"] if not p.get("substitute_for")] == ["A2", "A3", "NOLEND"]
    assert by["NOLEND"]["account"] is False and "NOLEND2" not in by
    assert by["SPARE"]["substitute_for"] == "NOLEND" and by["SPARE"]["account"] is True and by["SPARE"]["rank"] == 4
    assert f["account"]["open"] == 3
    assert f["record"]["new_picks"] == 3                                      # the all-signals record never counts a stand-in
    led = pd.read_csv(tmp_path / "shadow" / "switch_setups.csv").set_index("symbol")
    assert led.loc["SPARE", "substitute_for"] == "NOLEND" and pd.isna(led.loc["A2", "substitute_for"])
    assert switcher.finalize(tmp_path, pd.Timestamp("2026-12-07 14:31", tz="UTC"), late=True) is None    # only once


def test_late_picks_are_flagged(tmp_path, monkeypatch):
    f = _sub_day(tmp_path, monkeypatch, late=True)
    assert f["finalized"] is True and f["finalized_late"] is True
    led = pd.read_csv(tmp_path / "shadow" / "switch_setups.csv")
    assert (led.loc[led["source"] != "start", "late"] == 1).all()
    assert all(r["evidence"]["late"] is True for r in setups.read(tmp_path / "days" / "2026-12-07"))
    assert json.loads((tmp_path / "shadow" / "switch_days" / "2026-12-07.json").read_text())["finalized_late"] is True


def test_overseer_reports_a_day_with_no_picks():
    from tradebot.overseer import checks as C
    assert C.check_switcher("2026-12-07", "2026-12-07", True, 120) == []
    assert C.check_switcher("2026-12-07", "2026-12-07", False, 30) == []      # the late window is still open
    a = C.check_switcher("2026-12-07", "2026-12-07", False, 61)
    assert a[0].key == "switcher_picks" and a[0].level == "alert" and a[0].halt is False
    assert C.check_switcher("2026-12-04", "2026-12-07", False, 61)[0].key == "switcher_candidates"


def test_benchmark_account_runs_beside_the_switcher_on_the_same_terms(tmp_path, monkeypatch):
    d = json.loads(switcher.START_FILE.read_text())
    d["account"].update(carry_in=False, require_borrow=True)
    f = tmp_path / "start.json"
    f.write_text(json.dumps(d))
    monkeypatch.setattr(switcher, "START_FILE", f)
    table = {"ibkr": {"NOLEND": None, "BBB": [5.0, 1000]}}
    sw = _switch("2026-12-04", [])
    assert switcher.bench_finalize(tmp_path, sw, "2026-12-04", "2026-12-07", table) == 0          # nothing published yet
    assert switcher.bench_nightly(tmp_path, None, sw, "2026-12-07")["waiting"].startswith("Waiting")
    sw["benchmark"] = {"signals": ["NOLEND", "BBB", "TJX"], "settings": {"min_odds": 0.03, "hold": 5, "stop": None},
                       "tier": "small", "borrow_flat_per_year": 0.5}
    assert switcher.bench_finalize(tmp_path, sw, "2026-12-03", "2026-12-07", table) == 0          # table is for another session
    assert switcher.bench_finalize(tmp_path, sw, "2026-12-04", "2026-12-07", table) == 2          # TJX never
    led = pd.read_csv(tmp_path / "shadow" / switcher.BENCH_FILE).set_index("symbol")
    assert str(led.loc["BBB", "account"]) == "True" and led.loc["BBB", "stake_gbp"] == 100.0 and led.loc["BBB", "source"] == "benchmark"
    assert str(led.loc["NOLEND", "account"]) == "False" and "no shares" in led.loc["NOLEND", "account_why"]
    assert switcher.bench_finalize(tmp_path, sw, "2026-12-04", "2026-12-07", table) == 0          # once a session


def test_squeeze_rule_signals_come_from_the_live_rule(monkeypatch):
    """A stock that tripled, then went three sessions without a new high, is a signal on that third session only."""
    days = 60
    idx = pd.bdate_range("2026-09-01", periods=days)
    px = np.full(days, 10.0)
    px[40:] = [35, 36, 34, 33, 32] + [32] * 15                 # 3.5x its 10-day low on day 40, high on day 41
    p = {k: pd.DataFrame({"SQZ": px, "FLAT": 20.0, "SPY": 100.0}, index=idx) for k in ("open", "high", "low", "close", "rclose")}
    p["volume"] = pd.DataFrame({"SQZ": 5e6, "FLAT": 5e6, "SPY": 5e7}, index=idx)
    mkt = shadow.market(p, {"SPY"})
    hits = {t: [s for s, _, _ in switcher.squeeze_signals(mkt, t, "small")] for t in range(40, 50)}
    assert hits[44] == ["SQZ"] and all(not v for t, v in hits.items() if t != 44)
    peak = switcher.squeeze_signals(mkt, 44, "small")[0][2]
    assert peak == 36.0 and round(switcher.squeeze_stop(32.0, peak), 4) == round(36.72 / 32 - 1, 4)


def test_account_skips_a_short_whose_single_share_costs_more_than_the_stake(tmp_path, monkeypatch):
    monkeypatch.setattr(switcher, "START_FILE", switcher.START_FILE)
    (tmp_path / "autolab").mkdir()
    (tmp_path / "shadow").mkdir()
    sw = _switch("2026-12-04", [_row("squeeze_short_live_rule", "small", "short", True, 0.09, {"hold": 10})])
    (tmp_path / "autolab" / "switch_today.json").write_text(json.dumps(sw))
    cand = [{"strategy": "squeeze_short_live_rule", "tier": "small", "side": "short", "symbol": s, "settings": {"hold": 10, "peak": 300.0},
             "close": c, "easy_to_borrow": None} for s, c in (("DEAR", 316.19), ("CHEAP", 12.0))]
    (tmp_path / "shadow" / "switch_candidates.json").write_text(json.dumps(
        {"signal_date": "2026-12-04", "for_session": "2026-12-07", "candidates": cand,
         "parts": [{"strategy": "squeeze_short_live_rule", "tier": "small", "side": "short", "wired": "bot", "why": None, "candidates": ["DEAR", "CHEAP"]}]}))
    f = switcher.finalize(tmp_path, pd.Timestamp("2026-12-07 14:01", tz="UTC"))
    by = {p["symbol"]: p for p in f["picks"]}
    assert by["DEAR"]["account"] is False and "one share" in by["DEAR"]["account_why"]       # the 10% stake, £200, is about $254
    assert by["CHEAP"]["account"] is True and f["account"]["open"] == 1


def test_account_stakes_by_expected_gain_with_the_evidence_floor_and_logs_the_other_two(tmp_path, monkeypatch):
    f = _short_day(tmp_path, monkeypatch, True, {"as_of": "2026-12-05", "ibkr": {"NOLEND": None, "LEND": [12.5, 40000], "UNKNOWN": [90.0, 500]}})
    by = {p["symbol"]: p for p in f["picks"]}
    # no confidence block in the research file yet: 5% expected from 40 past trades gives the 10% ceiling on both stakes
    assert by["LEND"]["stake_gbp"] == 200.0 and by["LEND"]["stake_gain_gbp"] == 200.0 and by["LEND"]["stake_flat_gbp"] == 100.0
    assert by["LEND"]["conf_source"] == "bot" and by["LEND"]["conf_past_trades"] == 40 and by["LEND"]["conf_lower_bound_pct"] is None
    assert by["NOLEND"]["stake_gain_pct"] == 10.0 and by["NOLEND"]["account"] is False       # logged for every pick, taken or not
    led = pd.read_csv(tmp_path / "shadow" / "switch_setups.csv").set_index("symbol")
    assert led.loc["LEND", "stake_flat_gbp"] == 100.0 and led.loc["LEND", "stake_gbp"] == 200.0 and led.loc["LEND", "conf_source"] == "bot"
    # the research loop's own block wins, converted to percent
    z = switcher.sizing({"expected_net": 0.03, "past_trades": 8, "spread": 0.2, "lower_bound": -0.0024,
                         "stake_expected_gain": 0.075, "stake_with_evidence_floor": 0.05, "stake_rule": "x"}, 3.0, 40)
    assert z == {"conf_past_trades": 8, "conf_spread_pct": 20.0, "conf_lower_bound_pct": -0.24, "stake_gain_pct": 7.5,
                 "stake_floor_pct": 5.0, "conf_source": "research"}
    assert switcher.sizing(None, 3.0, 8)["stake_gain_pct"] == 7.5 and switcher.sizing(None, 3.0, 8)["stake_floor_pct"] == 5.0
    assert switcher.sizing(None, 0.6, 50)["stake_gain_pct"] == 2.5 and switcher.sizing(None, None, 5)["stake_gain_pct"] is None
    assert switcher.sizing(None, 9.0, None)["stake_floor_pct"] == 5.0                        # trade count unknown: the flat 5%


def test_account_stake_rule_can_go_back_to_flat(tmp_path, monkeypatch):
    f = _short_day(tmp_path, monkeypatch, True, TABLE, {"stake_rule": "flat"})
    by = {p["symbol"]: p for p in f["picks"]}
    assert by["LEND"]["stake_gbp"] == 100.0 and by["LEND"]["stake_floor_gbp"] == 200.0


def test_open_move_and_spread_are_copied_onto_the_pick_from_the_first_pass_after_the_open(tmp_path):
    _finalized(tmp_path)
    old = tmp_path / "shadow" / "switch_intraday.csv"
    old.write_text("date,at,phase,symbol,move_pct\n2026-12-04,09:31,open,OLD,1.5\n")       # a log from before the new columns
    alp = _Alp(trades={"S1": {"p": 9.0, "t": "2026-12-07T14:31:00Z"}}, quotes={"S1": {"bp": 8.9, "ap": 9.1, "t": "2026-12-07T14:31:00Z"}})
    rows = switcher.recheck(tmp_path, pd.Timestamp("2026-12-07 09:32", tz="America/New_York"), alp, "open", 0)
    assert rows[0]["spread_pct"] == 2.222 and rows[1]["spread_pct"] is None
    log = pd.read_csv(old)
    assert list(log.columns) == switcher.RECHECK_COLS and log["symbol"].tolist()[:2] == ["OLD", "S1"]
    led = pd.DataFrame([{"symbol": "S1", "entry_date": "2026-12-07"}, {"symbol": "L1", "entry_date": "2026-12-07"},
                        {"symbol": "S1", "entry_date": "2026-12-08"}]).reindex(columns=switcher.COLS)
    led = switcher.open_facts(tmp_path, led)
    assert led.loc[0, "open_move_pct"] == 10.0 and led.loc[0, "open_spread_pct"] == 2.222
    assert pd.isna(led.loc[1, "open_move_pct"]) and pd.isna(led.loc[2, "open_move_pct"])    # no price, or another day: left blank


# ---------- live borrow figures from the crawler, and the borrow-fee skip ----------
def _live(rows, age=41, as_of="2026-12-07T13:20:00Z"):
    class C:
        configured = True

        def borrow(self, symbols):
            return {"as_of": as_of, "age_minutes": age, "ibkr_file_time": "x",
                    "items": [{"symbol": t, "listed": t in rows, "fee_pct_year": rows[t][0] if t in rows else None,
                               "available_shares": rows[t][1] if t in rows else None} for t in symbols]}
    return lambda symbols: switcher.live_borrow(symbols, C())


def test_live_borrow_reads_the_crawler_and_spells_share_classes_one_way():
    got = _live({"BRK.B": (0.25, 10_000_000), "LEND": (12.5, 40000)})(["BRK B", "LEND", "NOPE"])
    assert got["source"] == "crawler" and got["age_minutes"] == 41
    assert got["ibkr"] == {"BRK B": [0.25, 10_000_000], "LEND": [12.5, 40000], "NOPE": None}
    assert _live({"LEND": (1, 1)}, age=400)(["LEND"]) is None                  # too old: the nightly list stays in charge
    assert _live({"LEND": (1, 1)}, as_of=None)(["LEND"]) is None

    class Broken:
        configured = True

        def borrow(self, symbols):
            raise RuntimeError("boom")
    assert switcher.live_borrow(["LEND"], Broken()) is None                    # never raises

    class Off:
        configured = False
    assert switcher.live_borrow(["LEND"], Off()) is None


def test_fee_rule_counts_only_the_fee_above_the_rate_the_tests_assumed():
    c = {"ibkr_fee_pct": 737.0, "expected_net_pct": 3.42, "settings": {"hold": 10}, "borrow_flat_per_year": 0.5}
    assert "737% a year" in switcher.fee_too_dear(c) and "28.3% over the hold" in switcher.fee_too_dear(c)
    assert switcher.fee_too_dear({**c, "ibkr_fee_pct": 60.0}) is None          # 10 points above the assumed 50%: 0.4% over the hold
    assert switcher.fee_too_dear({**c, "ibkr_fee_pct": None}) is None          # not known is never treated as too dear
    assert switcher.borrow_cost_pct(365, 5) == 7.0                             # 5 sessions = 7 calendar days


def test_account_uses_the_live_feed_and_skips_a_short_whose_fee_eats_the_edge(tmp_path, monkeypatch):
    d = json.loads(switcher.START_FILE.read_text())
    d["account"].update(carry_in=False, require_borrow=True)
    f = tmp_path / "start.json"
    f.write_text(json.dumps(d))
    monkeypatch.setattr(switcher, "START_FILE", f)
    (tmp_path / "autolab").mkdir()
    (tmp_path / "shadow").mkdir()
    sw = _switch("2026-12-04", [_row("crash_odds_short", "small", "short", True, 0.05, {"hold": 10, "stop": None},
                                     signals=["DEAR", "LEND", "STALE"], borrow_flat_per_year=0.5)])
    (tmp_path / "autolab" / "switch_today.json").write_text(json.dumps(sw))
    (tmp_path / "shadow" / "switch_candidates.json").write_text(json.dumps(
        {"signal_date": "2026-12-04", "for_session": "2026-12-07", "candidates": [], "parts": []}))
    # the nightly list is a day behind: it does not show DEAR at all, and has an old fee for LEND
    (tmp_path / "shadow" / "switch_borrow.json").write_text(json.dumps(
        {"as_of": "2026-12-05", "ibkr": {"DEAR": None, "LEND": [30.0, 100], "STALE": [5.0, 700]}}))

    def live(symbols):                                                         # the crawler answers for two of the three
        return _live({"DEAR": (737.0, 3000), "LEND": (12.5, 40000)})([s_ for s_ in symbols if s_ != "STALE"])
    out = switcher.finalize(tmp_path, pd.Timestamp("2026-12-07 14:01", tz="UTC"), live=live)
    by = {p["symbol"]: p for p in out["picks"]}
    assert by["DEAR"]["borrowable"] is True and by["DEAR"]["ibkr_fee_pct"] == 737.0 and by["DEAR"]["borrow_source"] == "crawler"
    assert by["DEAR"]["account"] is False and by["DEAR"]["account_why"].startswith("borrow fee too high")
    assert by["LEND"]["account"] is True and by["LEND"]["ibkr_fee_pct"] == 12.5 and by["LEND"]["borrow_as_of"] == "2026-12-07T13:20:00Z"
    assert by["STALE"]["account"] is True and by["STALE"]["borrow_source"] == "nightly" and by["STALE"]["borrow_as_of"] == "2026-12-05"
    assert out["borrow_live_as_of"] == "2026-12-07T13:20:00Z" and out["borrow_as_of"] == "2026-12-05"
    led = pd.read_csv(tmp_path / "shadow" / "switch_setups.csv").set_index("symbol")
    assert led.loc["DEAR", "borrow_source"] == "crawler" and "borrow fee too high" in led.loc["DEAR", "account_why"]
    assert str(led.loc["DEAR", "account"]) == "False" and led.loc["STALE", "borrow_source"] == "nightly"
    rec = {r["symbol"]: r["evidence"] for r in setups.read(tmp_path / "days" / "2026-12-07")}
    assert rec["DEAR"]["borrow_source"] == "crawler" and rec["DEAR"]["account"] is False
    assert [x for x in out["account"]["passed_over"] if x["symbol"] == "DEAR"]
    kept = json.loads((tmp_path / "shadow" / "switch_borrow.json").read_text())
    assert kept["ibkr"]["DEAR"] == [737.0, 3000] and kept["live"]["DEAR"] == "2026-12-07T13:20:00Z" and "STALE" not in kept["live"]


def test_crawler_down_means_the_nightly_list_decides_as_before(tmp_path, monkeypatch):
    monkeypatch.setattr(switcher, "live_borrow", lambda symbols, client=None: None)
    f = _short_day(tmp_path, monkeypatch, True, TABLE)
    by = {p["symbol"]: p for p in f["picks"]}
    assert by["NOLEND"]["account"] is False and by["LEND"]["account"] is True and by["LEND"]["borrow_source"] == "nightly"
    assert f.get("borrow_live_as_of") is None


def test_provisional_picks_show_the_real_fee_and_what_the_account_would_do():
    sel = {"picks": [{"symbol": "DEAR", "side": "short", "expected_net_pct": 3.42, "settings": {"hold": 10}, "borrow_flat_per_year": 0.5},
                     {"symbol": "GONE", "side": "short", "expected_net_pct": 5.0, "settings": {"hold": 10}},
                     {"symbol": "LONG", "side": "long", "expected_net_pct": 2.0}]}
    out = switcher.annotate(sel, {"as_of": "2026-12-05", "ibkr": {"DEAR": [737.0, 3000], "GONE": None}, "live": {"DEAR": "2026-12-07T13:20:00Z"}})
    a, b, c = out["picks"]
    assert a["ibkr_fee_pct"] == 737.0 and a["borrow_source"] == "crawler" and a["borrow_warning"].startswith("borrow fee too high")
    assert b["borrowable"] is False and "no shares" in b["borrow_warning"] and b["borrow_source"] == "nightly"
    assert "ibkr_fee_pct" not in c and "account" not in a                      # nothing is decided before 2:01 PM


def test_benchmark_pays_the_real_borrow_fee_when_ibkr_shows_one(tmp_path, monkeypatch):
    d = json.loads(switcher.START_FILE.read_text())
    d["account"].update(carry_in=False, require_borrow=True)
    f = tmp_path / "start.json"
    f.write_text(json.dumps(d))
    monkeypatch.setattr(switcher, "START_FILE", f)
    sw = {"as_of": "2026-12-04", "benchmark": {"strategy": "crash_odds_short", "tier": "small", "signals": ["DEAR"],
                                               "settings": {"hold": 5}, "borrow_flat_per_year": 0.5, "max_new_trades_a_day": 1}}
    table = {"as_of": "2026-12-05", "ibkr": {"DEAR": [737.0, 3000]}, "live": {"DEAR": "2026-12-07T13:20:00Z"}}
    assert switcher.bench_finalize(tmp_path, sw, "2026-12-04", pd.Timestamp("2026-12-07").date(), table) == 1
    row = pd.read_csv(tmp_path / "shadow" / "benchmark_setups.csv").iloc[0]
    assert row["borrow_per_year"] == 7.37 and row["borrow_source"] == "crawler" and bool(row["account"]) is True


def test_ten_slot_account_is_recorded_beside_the_main_one_and_never_changes_it(tmp_path, monkeypatch):
    # one slot against two, to fill the main account at once: LEND goes to both, UNKNOWN only to the wider one
    f = _short_day(tmp_path, monkeypatch, True, TABLE, {"max_open": 1, "wide": {"max_open": 2}})
    by = {p["symbol"]: p for p in f["picks"]}
    assert by["LEND"]["account"] is True and by["LEND"]["account10"] is True and by["LEND"]["stake10_gbp"] == by["LEND"]["stake_gbp"] == 200.0
    assert by["UNKNOWN"]["account"] is False and "slots are full" in by["UNKNOWN"]["account_why"]
    assert by["UNKNOWN"]["account10"] is True and by["UNKNOWN"]["stake10_gbp"] == 200.0
    assert by["NOLEND"]["account10"] is False and "no shares" in by["NOLEND"]["account10_why"]      # the same borrow skip
    assert f["account"]["open"] == 1 and f["account"]["max_open"] == 1
    assert f["account10"]["open"] == 2 and f["account10"]["max_open"] == 2 and f["account10"]["value_gbp"] == 2000.0
    assert [x["symbol"] for x in f["account10"]["passed_over"]] == ["NOLEND"]
    led = pd.read_csv(tmp_path / "shadow" / "switch_setups.csv").set_index("symbol")
    assert str(led.loc["UNKNOWN", "account10"]) == "True" and str(led.loc["UNKNOWN", "account"]) == "False"
    again = switcher._ledger(tmp_path)                                                   # survives a reload
    assert switcher.account(again, f["book"], "2026-12-07", "10")["open"] == 2
    r = feeds.switcher_review(tmp_path)
    assert any("10-slot account" in x for x in feeds.switcher_headlines(r)) and any("10-slot account" in x for x in feeds.switcher_report_lines(r))


def test_without_the_wide_setting_there_is_no_second_account(tmp_path, monkeypatch):
    d = json.loads(switcher.START_FILE.read_text())
    d["account"].pop("wide")
    f0 = tmp_path / "s.json"
    f0.write_text(json.dumps(d))
    monkeypatch.setattr(switcher, "START_FILE", f0)
    assert switcher.account(pd.DataFrame(columns=switcher.COLS), [], "2026-12-07", "10") is None
    assert switcher.account(pd.DataFrame(columns=switcher.COLS), [], "2026-12-07")["max_open"] == 5
