"""Shadow strategies: research signals on a synthetic panel become setups (records only) and are scored
forward with the research simulator once their holding period has passed."""
import json

import numpy as np
import pandas as pd

from tradebot.pipeline import registry, setups, shadow


def _panel(days: int, gap_day: int | None):
    """30 liquid stocks, flat at $50 on 1m shares/day; AAA gaps 25% up and closes at the high on 5x volume."""
    idx = pd.bdate_range("2026-09-01", periods=days)
    syms = [f"S{i:02d}" for i in range(29)] + ["AAA"]
    c = pd.DataFrame(50.0, index=idx, columns=syms)
    o, h, l, v = c.copy(), c * 1.01, c * 0.99, pd.DataFrame(1e6, index=idx, columns=syms)
    if gap_day is not None:
        d = idx[gap_day]
        o.loc[d, "AAA"], c.loc[d, "AAA"], h.loc[d, "AAA"], l.loc[d, "AAA"], v.loc[d, "AAA"] = 62.5, 66.0, 66.0, 62.0, 5e6
        after = idx[gap_day + 1:]
        for k, dd in enumerate(after):                           # drifts up 0.5% a day afterwards
            px = 66.0 * 1.005 ** (k + 1)
            o.loc[dd, "AAA"], c.loc[dd, "AAA"], h.loc[dd, "AAA"], l.loc[dd, "AAA"] = px, px, px * 1.002, px * 0.998
    return {"open": o, "high": h, "low": l, "close": c, "volume": v, "rclose": c.copy()}, set()


def test_registry_has_shadow_entries_that_never_trade():
    reg = registry.load()
    shadows = [n for n, s in reg.items() if s["ladder"] == "shadow"]
    assert "gap_hold_long" in shadows and len(shadows) >= 8
    assert not any(registry.may_trade(n) for n in shadows)
    assert registry.may_trade("reclaim")


def test_plan_runs_price_ideas_and_waits_for_sec_ones():
    p = {x["strategy"]: x for x in shadow.plan()}
    assert p["gap_hold_long"]["waiting"] is None and p["gap_hold_long"]["fam"].name == "gap_hold_long"
    assert "SEC" in p["news_insider_buy_long"]["waiting"]
    assert p["deadcat_short"]["side"] == "short"


def test_signal_becomes_setup_then_scored(tmp_path):
    gap_day = 40
    # night of the gap: one setup, recorded in setups.jsonl, nothing traded
    p, _ = _panel(gap_day + 1, gap_day)
    day = p["close"].index[-1]
    first_now = pd.Timestamp(f"{day.date()} 21:30", tz="UTC")
    s = shadow.run(tmp_path, first_now, build=lambda now, extra: _panel(gap_day + 1, gap_day), is_open=lambda: False)
    g = next(r for r in s["strategies"] if r["strategy"] == "gap_hold_long")
    assert g["today"] == ["AAA"] and g["open"] == ["AAA"] and s["error"] is None
    rec = setups.read(tmp_path / "days" / str(day.date()))
    assert [(r["strategy"], r["symbol"], r["side"]) for r in rec] == [("gap_hold_long", "AAA", "buy")]
    assert rec[0]["ladder"] == "shadow" and rec[0]["evidence"]["entry"] == "next open" and rec[0]["stop_pct"] == 10.0

    # 25 sessions later: the 20-day hold is over, so the setup is scored with the research simulator
    p2, _ = _panel(gap_day + 26, gap_day)
    later = p2["close"].index[-1]
    s2 = shadow.run(tmp_path, pd.Timestamp(f"{later.date()} 21:30", tz="UTC"),
                    build=lambda now, extra: _panel(gap_day + 26, gap_day), is_open=lambda: False)
    g2 = next(r for r in s2["strategies"] if r["strategy"] == "gap_hold_long")
    assert g2["closed"] == 1 and g2["open"] == [] and g2["net_pct"] > 9          # ~+10.5% gross over 20 days
    led = pd.read_csv(tmp_path / "shadow" / "setups.csv")
    row = led[led["strategy"] == "gap_hold_long"].iloc[0]
    assert row["status"] == "closed" and int(row["days"]) == 20 and row["net_pct"] < row["gross_pct"]
    assert json.loads((tmp_path / "shadow" / "latest.json").read_text())["strategies"]


def test_no_setups_on_a_holiday_or_stale_bar(tmp_path):
    p, _ = _panel(45, 40)
    day_after = p["close"].index[-1] + pd.Timedelta(days=1)
    s = shadow.run(tmp_path, pd.Timestamp(f"{day_after.date()} 21:30", tz="UTC"), build=lambda now, extra: _panel(45, 40), is_open=lambda: False)
    assert all(not r["today"] for r in s["strategies"])
    assert not (tmp_path / "days").exists()


def test_tjx_never_recorded_as_eligible(tmp_path):
    def build(now, extra):
        p, f = _panel(41, 40)
        return {k: v.rename(columns={"AAA": "TJX"}) for k, v in p.items()}, f
    p, _ = _panel(41, 40)
    day = p["close"].index[-1]
    s = shadow.run(tmp_path, pd.Timestamp(f"{day.date()} 21:30", tz="UTC"), build=build, is_open=lambda: False)
    rec = setups.read(tmp_path / "days" / str(day.date()))
    assert rec and not rec[0]["eligible"] and "TJX" in rec[0]["evidence"]["skipped"]
    assert all(r["open"] == [] for r in s["strategies"])


def test_failure_is_reported_not_raised(tmp_path):
    def broken(now, extra):
        raise RuntimeError("alpaca down")
    s = shadow.run(tmp_path, pd.Timestamp("2026-12-04 21:30", tz="UTC"), build=broken, is_open=lambda: False)
    assert "alpaca down" in s["error"] and (tmp_path / "shadow" / "latest.md").exists()


def test_skips_while_open_and_runs_once_a_night(tmp_path):
    p, _ = _panel(41, 40)
    now = pd.Timestamp(f"{p['close'].index[-1].date()} 21:30", tz="UTC")
    calls = []

    def build(n, extra):
        calls.append(1)
        return _panel(41, 40)
    assert shadow.run(tmp_path, now, build=build, is_open=lambda: True) is None and not calls
    assert shadow.run(tmp_path, now, build=build, is_open=lambda: False) is not None
    assert shadow.run(tmp_path, now, build=build, is_open=lambda: False) is None and len(calls) == 1


def test_short_setups_carry_the_borrow_flag(tmp_path):
    from tradebot.pipeline import shadow as sh
    p, f = _panel(41, None)
    mkt = sh.market(p, f)
    plans = [x for x in sh.plan() if x["strategy"] == "gap_hold_long"]
    plans = [{**plans[0], "strategy": "deadcat_short", "side": "short", "fam": _Always()}]
    out, rows = sh.new_setups(mkt, plans, pd.DataFrame(columns=sh.COLS), {"universe": {"excluded_symbols": []}},
                              borrow={"AAA": False, "S00": True})
    by = {s["symbol"]: s["evidence"] for s in out}
    assert by["AAA"]["easy_to_borrow"] is False and by["S00"]["easy_to_borrow"] is True and by["S01"]["easy_to_borrow"] is None
    assert len(rows) == 30 and all(r["side"] == "short" for r in rows)


class _Always:
    name = "always"

    def sig(self, mkt, tier, p):
        return np.ones((mkt.T, mkt.N), dtype=bool)


def test_families_with_their_own_simulator_wait_and_errors_stay_per_strategy(tmp_path):
    p = {x["strategy"]: x for x in shadow.plan()}
    assert p["ext_volume_gap_fade_short"]["waiting"]            # no fam.signal: never called in the nightly step
    assert "smallcap_fade_short_book" not in p                  # on the paper step since 12 Dec 2026 (tradebot.shorts.run)

    class Broken:
        name = "broken"

        def sig(self, mkt, tier, params):
            raise ValueError("bad idea")
    panel_, f = _panel(41, 40)
    mkt = shadow.market(panel_, f)
    good = p["gap_hold_long"]
    bad = {**good, "strategy": "deadcat_short", "fam": Broken()}
    out, rows = shadow.new_setups(mkt, [bad, good], pd.DataFrame(columns=shadow.COLS), {"universe": {"excluded_symbols": []}})
    assert [s["symbol"] for s in out] == ["AAA"] and "bad idea" in bad["error"]
