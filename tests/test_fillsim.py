"""Fill simulator: bid/ask fills capped at 10% of displayed size, and never an invented fill."""
import pandas as pd

from tradebot import fillsim
from tradebot.fillsim import NS, simulate

T0 = int(pd.Timestamp("2026-12-14 09:30:00", tz="America/New_York").tz_convert("UTC").value)


def Q(rows):
    return pd.DataFrame([{"t": T0 + int(s * NS), "bid": b, "ask": a, "bid_size": bs, "ask_size": az} for s, b, a, bs, az in rows])


def test_buy_pays_the_ask_and_sell_gets_the_bid():
    q = Q([(2, 9.98, 10.02, 5000, 5000)])
    b = simulate(q, "buy", 100, T0)
    s = simulate(q, "short", 100, T0)
    assert (b["avg_price"], b["filled_qty"], b["takes"], b["seconds_to_first"]) == (10.02, 100, 1, 2.0)
    assert s["avg_price"] == 9.98 and b["mid"] == 10.0 and b["spread_pct"] == 0.4
    assert b["cost_vs_mid_pct"] == 0.2 and s["cost_vs_mid_pct"] == 0.2 and b["cost_vs_touch_pct"] == 0.0
    assert simulate(q, "cover", 10, T0)["avg_price"] == 10.02 and simulate(q, "sell", 10, T0)["avg_price"] == 9.98


def test_ten_percent_cap_spreads_the_order_and_can_leave_some_unfilled():
    q = Q([(2, 9.98, 10.00, 500, 1000), (3, 9.98, 10.00, 500, 1000), (8, 9.99, 10.05, 500, 2000), (400, 9.99, 10.05, 500, 9000)])
    r = simulate(q, "buy", 250, T0)
    # 100 at 10.00, the quote a second later is too soon, 150 of the 200 allowed at 10.05
    assert (r["filled_qty"], r["takes"], r["avg_price"], r["seconds_to_last"], r["reason"]) == (250, 2, 10.03, 8.0, "")
    r = simulate(q, "buy", 1000, T0)
    assert r["filled_qty"] == 300 and r["fill_pct"] == 30.0 and r["reason"].startswith("partly filled")     # the 400 s quote is past the limit
    assert simulate(Q([(2, 1.0, 1.01, 5, 5)]), "buy", 10, T0)["reason"] == "displayed size too small to take 10% of"


def test_never_invents_a_fill():
    assert simulate(None, "buy", 10, T0)["reason"] == "no quotes recorded for this stock"
    assert simulate(Q([(-600, 9.9, 10.0, 900, 900)]), "buy", 10, T0)["reason"] == "no quote after the decision"   # stale pre-market line
    assert simulate(Q([(2, 0, 10.0, 900, 900), (3, 10.1, 10.0, 900, 900)]), "buy", 10, T0)["filled_qty"] == 0       # empty or crossed
    assert simulate(Q([(0.2, 9.9, 10.0, 900, 900)]), "buy", 10, T0)["seconds_to_first"] == 0.2                      # standing, recent quote
    assert simulate(Q([(2, 9.9, 10.0, 900, 900)]), "buy", 0, T0)["reason"] == "no quantity"


def test_limit_orders_take_inside_the_limit_or_rest_until_traded_through():
    q = Q([(2, 9.98, 10.02, 5000, 5000), (20, 9.95, 9.99, 5000, 5000)])
    r = simulate(q, "buy", 100, T0, "limit", 10.00)
    assert r["avg_price"] == 9.99 and r["seconds_to_first"] == 20.0
    assert simulate(q.iloc[:1], "buy", 100, T0, "limit", 10.00)["reason"] == "limit never reached"
    tr = pd.DataFrame([{"t": T0 + 5 * NS, "price": 10.00, "size": 5000}, {"t": T0 + 6 * NS, "price": 9.99, "size": 600}])
    r = simulate(q.iloc[:1], "buy", 100, T0, "limit", 10.00, trades=tr)
    assert r["filled_qty"] == 60 and r["avg_price"] == 10.0          # the print AT the limit does not fill us; 10% of the one through it does
    assert simulate(q, "buy", 100, T0, "limit")["reason"] == "limit order without a limit"


def test_day_runner_sizes_picks_at_the_open_and_compares_paper_fills(tmp_path, monkeypatch):
    state = tmp_path / "log"
    (state / "shadow").mkdir(parents=True)
    pd.DataFrame([{"signal_date": "2026-12-11", "symbol": "AAA", "side": "short", "part": "reverse_split_short", "entry_date": "2026-12-14", "stake_gbp": 100},
                  {"signal_date": "2026-12-11", "symbol": "NOQ", "side": "buy", "part": "gap_hold_long", "entry_date": "2026-12-14", "stake_gbp": ""},
                  {"signal_date": "2026-12-01", "symbol": "OLD", "side": "buy", "part": "x", "entry_date": "2026-12-02", "stake_gbp": 100}]
                 ).to_csv(state / "shadow" / "switch_setups.csv", index=False)
    (state / "shadow" / "switch.json").write_text('{"account": {"value_gbp": 2000, "stake_pct": 5}}')
    pd.DataFrame([{"date": "2026-12-14", "time": "10:01", "strategy": "reclaim", "symbol": "BBB", "side": "buy", "qty": 4, "fill_price": 50.00}]
                 ).to_csv(state / "fills.csv", index=False)
    from tradebot.orderflow import features
    l1 = pd.DataFrame([{"ts": T0 + 2 * NS, "symbol": "AAA", "bid": 4.98, "ask": 5.02, "bid_size": 100, "ask_size": 800},
                       {"ts": T0 + 8 * NS, "symbol": "AAA", "bid": 4.96, "ask": 5.02, "bid_size": 400, "ask_size": 800},
                       {"ts": T0 + 31 * 60 * NS + 2 * NS, "symbol": "BBB", "bid": 50.00, "ask": 50.10, "bid_size": 900, "ask_size": 900}])
    empty = pd.DataFrame(columns=["ts", "recv_ts", "symbol", "bid", "ask", "bid_size", "ask_size"])
    monkeypatch.setattr(features, "load", lambda d, stream: l1 if stream == "l1" else empty)
    rows = {r["symbol"]: r for r in fillsim.run(tmp_path / "2026-12-14", state)}
    assert set(rows) == {"AAA", "NOQ", "BBB"}
    a = rows["AAA"]                                    # GBP 100 = $127 at a $5.00 mid = 25 shares short, 10 then 15 at the bid
    assert (a["qty"], a["filled_qty"], a["takes"], a["avg_price"]) == (25, 25, 2, 4.968)
    assert rows["NOQ"]["reason"] == "no quotes recorded for this stock" and not rows["NOQ"]["filled_qty"]
    assert rows["BBB"]["avg_price"] == 50.10 and rows["BBB"]["paper_vs_sim_pct"] == 0.2      # the paper broker was kinder by 0.2%
    assert fillsim.run(tmp_path / "2026-12-14", state) == []                                 # a second run adds nothing
    s = fillsim.summary(state)
    assert (s["orders"], s["with_quotes"], s["filled"], s["fully_filled"], s["paper_kinder_by_pct"]) == (3, 2, 2, 2, 0.2)
