"""Fill simulator: what an order would really have got, from the recorded bid and ask. Records only.

Backtests assume the open or the close; paper brokers fill generously. This replays a decision against the
order-flow recorder's quotes (tradebot.orderflow, Level 1 or tick-by-tick) under the safeguards James approved
on 2 Dec 2026:

  - never invent a fill: no usable quote after the decision means no fill, and the reason is recorded
  - buys and covers pay the ask, sells and shorts get the bid
  - one take is at most 10% of the size displayed at that price (CAP)
  - a second take needs a later quote at least REFRESH seconds on (the same resting shares are not counted twice)
  - the order starts LATENCY seconds after the decision and gives up after MAX_WAIT; the rest stays unfilled
  - a limit order takes only while the touch is at or inside the limit; resting passively it fills only when a
    print trades THROUGH the limit (not at it), and then at most 10% of that print

simulate() is pure: it takes one symbol's quotes as a frame and returns a dict. run() applies it to a day's
decisions (the switcher's picks at the open, and the paper brokers' logged fills for comparison) and appends
to <state>/execution/sim_fills.csv.

    python -m tradebot.fillsim --day-dir /srv/tradebot/orderflow/2026-12-14 --state paper-log
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd

NS = 1_000_000_000
NY = "America/New_York"
CAP = 0.10                 # share of displayed size one take may have
LATENCY = 1.0              # seconds from decision to the first quote we may trade against
REFRESH = 5.0              # seconds before displayed size is treated as fresh liquidity
MAX_WAIT = 300.0           # seconds before the remainder is abandoned
BUYS = ("buy", "cover")
COLS = ["date", "time", "strategy", "symbol", "side", "order_type", "qty", "limit", "filled_qty", "fill_pct", "avg_price",
        "takes", "seconds_to_first", "seconds_to_last", "bid", "ask", "mid", "spread_pct", "displayed", "cost_vs_mid_pct",
        "cost_vs_touch_pct", "paper_fill", "paper_vs_sim_pct", "reason", "source"]


def simulate(bbo: pd.DataFrame, side: str, qty: float, t0: int, order_type: str = "market", limit: float | None = None,
             trades: pd.DataFrame | None = None, cap: float = CAP, latency: float = LATENCY, refresh: float = REFRESH,
             max_wait: float = MAX_WAIT) -> dict:
    """One order against one symbol's quotes.

    `bbo`: columns t (int64 ns UTC), bid, ask, bid_size, ask_size (sizes in shares), any order.
    `t0`: decision time, ns UTC. `trades` (optional): t, price, size, used only for a resting limit order.
    """
    buy = side in BUYS
    out = {"side": side, "order_type": order_type, "qty": float(qty), "limit": limit, "filled_qty": 0.0, "fill_pct": 0.0,
           "avg_price": None, "takes": 0, "seconds_to_first": None, "seconds_to_last": None, "bid": None, "ask": None,
           "mid": None, "spread_pct": None, "displayed": None, "cost_vs_mid_pct": None, "cost_vs_touch_pct": None, "reason": ""}
    if qty <= 0:
        return {**out, "reason": "no quantity"}
    if order_type == "limit" and not limit:
        return {**out, "reason": "limit order without a limit"}
    if bbo is None or not len(bbo):
        return {**out, "reason": "no quotes recorded for this stock"}
    q = bbo.sort_values("t", kind="stable")
    q = q[(q["bid"] > 0) & (q["ask"] > 0) & (q["ask"] >= q["bid"])]
    start, end = int(t0 + latency * NS), int(t0 + (latency + max_wait) * NS)
    t = q["t"].to_numpy("int64")
    i0 = int(np.searchsorted(t, start, side="left"))
    # the quote standing when the order arrives is tradable too, if it is recent (not a stale pre-market line)
    if i0 > 0 and (i0 == len(t) or t[i0] > start) and start - t[i0 - 1] <= 60 * NS:
        i0 -= 1
    win = q.iloc[i0:][q["t"].iloc[i0:] <= end] if i0 < len(q) else q.iloc[0:0]
    if not len(win):
        return {**out, "reason": "no quote after the decision"}
    first = win.iloc[0]
    mid = (first["bid"] + first["ask"]) / 2
    out.update(bid=float(first["bid"]), ask=float(first["ask"]), mid=round(float(mid), 4),
               spread_pct=round(float((first["ask"] - first["bid"]) / mid * 100), 4),
               displayed=float(first["ask_size"] if buy else first["bid_size"]))

    left, cost, last_take, first_t, last_t = float(qty), 0.0, None, None, None
    events = [(int(r.t), 0, r) for r in win.itertuples(index=False)]
    if order_type == "limit" and trades is not None and len(trades):
        tr = trades[(trades["t"] >= start) & (trades["t"] <= end)]
        events += [(int(r.t), 1, r) for r in tr.itertuples(index=False)]
        events.sort(key=lambda e: (e[0], e[1]))
    for ts, kind, r in events:
        if left <= 1e-9:
            break
        if kind == 0:
            px, size = (r.ask, r.ask_size) if buy else (r.bid, r.bid_size)
            if order_type == "limit" and ((buy and px > limit) or (not buy and px < limit)):
                continue
            if last_take is not None and ts - last_take < refresh * NS:
                continue
        else:                                             # a print through our resting limit
            if not ((buy and r.price < limit) or (not buy and r.price > limit)):
                continue
            px, size = limit, r.size
        take = min(left, np.floor(cap * float(size))) if np.isfinite(size) else 0.0
        if take < 1:
            continue
        left -= take
        cost += take * float(px)
        out["takes"] += 1
        if kind == 0:
            last_take = ts
        first_t = ts if first_t is None else first_t
        last_t = ts
    filled = float(qty) - left
    if filled <= 0:
        why = "limit never reached" if order_type == "limit" else "displayed size too small to take 10% of"
        return {**out, "reason": why}
    avg = cost / filled
    sign = 1 if buy else -1
    touch = out["ask"] if buy else out["bid"]
    out.update(filled_qty=filled, fill_pct=round(100 * filled / float(qty), 1), avg_price=round(avg, 4),
               seconds_to_first=round((first_t - t0) / NS, 2), seconds_to_last=round((last_t - t0) / NS, 2),
               cost_vs_mid_pct=round(sign * (avg / mid - 1) * 100, 4), cost_vs_touch_pct=round(sign * (avg / touch - 1) * 100, 4),
               reason="" if left <= 1e-9 else "partly filled: displayed size ran out before the time limit")
    return out


# ---- the day's decisions ----

def _ns(date: str, hhmmss: str) -> int:
    return int(pd.Timestamp(f"{date} {hhmmss}", tz=NY).tz_convert("UTC").value)


def decisions(state: Path, date: str, usd_per_gbp: float = 1.27) -> list[dict]:
    """What the bots decided on `date`: the switcher's picks (entered at the open, at the account's stake) and
    every paper fill logged in fills.csv (at its logged time, with the paper broker's fill for comparison)."""
    out = []
    f = state / "shadow" / "switch_setups.csv"
    if f.exists():
        led = pd.read_csv(f, dtype=str)
        acct = (json.loads((state / "shadow" / "switch.json").read_text()).get("account") or {}) if (state / "shadow" / "switch.json").exists() else {}
        default = float(acct.get("value_gbp") or 2000) * float(acct.get("stake_pct") or 5) / 100
        for r in led[led["entry_date"] == date].to_dict("records"):
            stake = pd.to_numeric(r.get("stake_gbp"), errors="coerce")
            out.append({"date": date, "time": "09:30:00", "strategy": r.get("part") or "strategy_switch_book", "symbol": r["symbol"],
                        "side": "short" if r.get("side") == "short" else "buy", "order_type": "market",
                        "usd": float(stake if np.isfinite(stake) else default) * usd_per_gbp, "source": "switcher pick"})
    for base, src in ((state, "alpaca paper"), (state / "ibkr", "ibkr paper")):
        f = base / "fills.csv"
        if not f.exists():
            continue
        fl = pd.read_csv(f, dtype=str)
        for r in fl[fl["date"] == date].to_dict("records"):
            t = str(r.get("time") or "")
            out.append({"date": date, "time": t if len(t) == 8 else t + ":00", "strategy": r.get("strategy") or "", "symbol": r["symbol"],
                        "side": r.get("side") or "buy", "order_type": "market", "qty": pd.to_numeric(r.get("qty"), errors="coerce"),
                        "paper_fill": pd.to_numeric(r.get("fill_price"), errors="coerce"), "source": src})
    return out


def run(day_dir: Path, state: Path, date: str | None = None) -> list[dict]:
    """Simulate the day's decisions against the recorder's quotes and append the rows to execution/sim_fills.csv."""
    from tradebot.orderflow import features
    day_dir, state = Path(day_dir), Path(state)
    date = date or day_dir.name
    todo = decisions(state, date)
    if not todo:
        return []
    want = {d["symbol"] for d in todo}
    l1, quotes = features.load(day_dir, "l1"), features.load(day_dir, "quotes")
    l1, quotes = l1[l1["symbol"].isin(want)], quotes[quotes["symbol"].isin(want)]
    if "halted" in l1 and len(l1):
        l1 = l1[~(l1["halted"].fillna(0) > 0)]            # no fills from quotes flagged as halted
    odd = l1["bid_size"].dropna() if len(l1) else pd.Series(dtype=float)
    if len(odd):                                          # sizes should be shares: most are then not round hundreds
        print(f"Quote sizes: {100 * float((odd % 100 != 0).mean()):.0f}% of {len(odd)} bid sizes are not multiples of 100 "
              "(near 0% would mean round lots, and the 10% cap would be 100 times too tight).")
    bbo = features.bbo_frame(l1.reset_index(drop=True), quotes.reset_index(drop=True))
    by_sym = {s: g for s, g in bbo.groupby("symbol")} if len(bbo) else {}
    f = state / "execution" / "sim_fills.csv"
    done = set()
    if f.exists():
        old = pd.read_csv(f, dtype=str)
        done = set(zip(old["date"], old["time"], old["symbol"], old["side"], old["source"]))
    rows = []
    for d in todo:
        if (d["date"], d["time"], d["symbol"], d["side"], d["source"]) in done:
            continue
        q = by_sym.get(d["symbol"])
        t0 = _ns(d["date"], d["time"])
        qty = d.get("qty")
        if (qty is None or not np.isfinite(qty)) and q is not None and len(q):
            at = q[q["t"] >= t0]
            ref = float((at.iloc[0]["bid"] + at.iloc[0]["ask"]) / 2) if len(at) else float("nan")
            qty = np.floor(d["usd"] / ref) if np.isfinite(ref) and ref > 0 else float("nan")
        if qty is None or not np.isfinite(qty) or qty < 1:
            r = simulate(None, d["side"], 0, t0)
            r["reason"] = "no quotes recorded for this stock" if q is None else "stake smaller than one share, or no quote to size from"
        else:
            r = simulate(q, d["side"], float(qty), t0, d["order_type"])
        paper = d.get("paper_fill")
        vs = None
        if paper is not None and np.isfinite(paper) and r["avg_price"]:
            vs = round((1 if d["side"] in BUYS else -1) * (r["avg_price"] / float(paper) - 1) * 100, 4)   # + = paper was kinder
        rows.append({"date": d["date"], "time": d["time"], "strategy": d["strategy"], "symbol": d["symbol"], **r,
                     "paper_fill": None if paper is None or not np.isfinite(paper) else float(paper), "paper_vs_sim_pct": vs,
                     "source": d["source"]})
    if rows:
        f.parent.mkdir(parents=True, exist_ok=True)
        new = not f.exists()
        with open(f, "a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=COLS, extrasaction="ignore")
            if new:
                w.writeheader()
            w.writerows(rows)
    return rows


def summary(state: Path, days: int = 45) -> dict | None:
    """For the reviewer and the dashboard: how the simulated fills compare, over the last `days` days."""
    f = Path(state) / "execution" / "sim_fills.csv"
    if not f.exists():
        return None
    d = pd.read_csv(f)
    if not len(d):
        return None
    d = d[d["date"] >= (pd.Timestamp(d["date"].max()) - pd.Timedelta(days=days)).strftime("%Y-%m-%d")]
    quoted = d[d["reason"].fillna("") != "no quotes recorded for this stock"]
    got = quoted[quoted["filled_qty"] > 0]
    med = lambda s: None if not s.notna().any() else round(float(s.median()), 3)
    return {"orders": int(len(d)), "with_quotes": int(len(quoted)), "filled": int(len(got)),
            "fully_filled": int((got["fill_pct"] >= 99.9).sum()), "median_cost_vs_mid_pct": med(got["cost_vs_mid_pct"]),
            "median_spread_pct": med(got["spread_pct"]), "median_seconds_to_last": med(got["seconds_to_last"]),
            "paper_kinder_by_pct": med(got["paper_vs_sim_pct"]), "last_date": str(d["date"].max()),
            "not_filled": quoted[quoted["filled_qty"] <= 0][["date", "symbol", "side", "reason"]].tail(10).to_dict("records")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--day-dir", required=True, help="one recorded day, e.g. /srv/tradebot/orderflow/2026-12-14")
    ap.add_argument("--state", required=True)
    ap.add_argument("--date", default=None)
    a = ap.parse_args()
    rows = run(Path(a.day_dir), Path(a.state), a.date)
    full = sum(1 for r in rows if r["fill_pct"] >= 99.9)
    print(f"Fill simulator {a.date or Path(a.day_dir).name}: {len(rows)} decisions, {full} filled in full, "
          f"{sum(1 for r in rows if 0 < r['fill_pct'] < 99.9)} in part, {sum(1 for r in rows if not r['filled_qty'])} not filled.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
