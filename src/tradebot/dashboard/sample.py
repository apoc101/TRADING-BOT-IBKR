"""A made-up paper-log folder for tests and for previewing the dashboard before real trades exist.

Every symbol, price and trade here is invented. Nothing reads it except the tests and
`python -m tradebot.dashboard.sample <folder>`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

COLS = ["sleeve", "symbol", "date", "entry_time", "entry_price", "qty", "entry_method", "exit_time", "exit_price",
        "exit_reason", "gross_usd", "fees_usd", "net_usd", "score", "matched_to"]
STRAT = ["MDT", "UHS", "VRSN", "EL", "ADP", "COST", "AME", "CDNS", "BR", "APH", "CHD", "AJG", "ACN", "AZO"]
RAND = ["CAG", "BAX", "AES", "CMS", "BEN", "CNP", "AMCR", "CPB", "BWA", "AAL", "CCL", "BBY", "ALK", "AIG"]
REASONS = ["target touched, closed below", "ratchet stop", "stop", "15:45 sale"]


def make(folder: Path, today: str = "2026-12-18", seed: int = 7) -> Path:
    rng = np.random.default_rng(seed)
    folder.mkdir(parents=True, exist_ok=True)
    days = pd.bdate_range(end=today, periods=13).strftime("%Y-%m-%d").tolist()
    rows = []
    trade_days = [d for i, d in enumerate(days[:-1]) if i % 2 == 0][:6]
    for i, d in enumerate(trade_days):
        for sleeve, names, edge in (("reclaim70", STRAT, 0.004), ("random", RAND, -0.001)):
            sym = names[i]
            entry = round(float(rng.uniform(40, 300)), 2)
            qty = int(500 // entry)
            ret = float(rng.normal(edge, 0.012))
            ex = round(entry * (1 + ret), 2)
            gross = round((ex - entry) * qty, 2)
            fees = 2.0
            rows.append(dict(sleeve=sleeve, symbol=sym, date=d, entry_time="11:3%d:12" % i, entry_price=entry, qty=qty,
                             entry_method="ask", exit_time="14:1%d:40" % i, exit_price=ex,
                             exit_reason=REASONS[int(rng.integers(len(REASONS)))], gross_usd=gross, fees_usd=fees,
                             net_usd=round(gross - fees, 2), score=float(rng.integers(70, 95)) if sleeve == "reclaim70" else float(rng.integers(20, 90)),
                             matched_to=None if sleeve == "reclaim70" else STRAT[i]))
    pd.DataFrame(rows, columns=COLS).to_csv(folder / "trades.csv", index=False)

    st = {"date": today, "traded": ["ACN", "AIG"], "seen": ["ACN@9"], "positions": [
        dict(sleeve="reclaim70", symbol="ACN", qty=1, entry=342.10, stop_price=328.42, stop_order_id="x", entry_time="12:01:05",
             entry_bar=10, checked_bar=12, date=today, entry_method="ask", limit=342.40, score=84.0, matched_to=None, ratchet=None),
        dict(sleeve="random", symbol="AIG", qty=6, entry=78.21, stop_price=75.08, stop_order_id="y", entry_time="12:01:09",
             entry_bar=10, checked_bar=12, date=today, entry_method="last trade +0.2%", limit=78.30, score=55.0, matched_to="ACN", ratchet=None)]}
    (folder / "state.json").write_text(json.dumps(st, indent=1))

    for d in days:
        dd = folder / "days" / d
        dd.mkdir(parents=True, exist_ok=True)
        ev = []
        for bar in range(0, 26):
            hh, mm = divmod(570 + 15 * (bar + 1) + 1, 60)
            if d == today and bar > 13:
                break
            ev.append(dict(time=f"{hh:02d}:{mm:02d}:20", kind="pass", bar=bar, open=0))
        sk = [("UHS", 93.0, "already traded today"), ("CAG", 41.0, "score 41.0 below 70"), ("BAX", 55.0, "score 55.0 below 70"),
              ("EL", 90.0, "daily loss halt: this trade's $20.00 risk would take $20.40 past $25.40"),
              ("AES", 62.0, "score 62.0 below 70"), ("ZZZ", None, "not eligible (price, liquidity or history)")]
        for j, (sym, sc, why) in enumerate(sk[: int(rng.integers(2, 6))]):
            ev.append(dict(time=f"1{1 + j % 4}:{16 + j:02d}:30", kind="signal", decision="skip", why=why, symbol=sym, bar=6 + j,
                           late=0, score=sc, eligible=why[:3] != "not", close=50.0, vwap=50.1))
        if d == today:
            ev += [dict(time="12:01:02", kind="signal", decision="buy", symbol="ACN", bar=9, late=0, score=84.0, eligible=True, close=342.0, vwap=341.8),
                   dict(time="12:01:05", kind="entry", sleeve="reclaim70", symbol="ACN", qty=1, entry=342.10, stop_price=328.42, entry_method="ask", limit=342.40, score=84.0),
                   dict(time="12:01:07", kind="benchmark_pick", symbol="AIG", matched_to="ACN", how="same price band (seed 1234)", decision="buy"),
                   dict(time="12:01:09", kind="entry", sleeve="random", symbol="AIG", qty=6, entry=78.21, stop_price=75.08, entry_method="last trade +0.2%", limit=78.30),
                   dict(time="12:31:40", kind="unresolved", sleeve="reclaim70", symbol="VRSN", what="buy", why="no fresh quote or trade")]
        ev.sort(key=lambda e: e["time"])
        (dd / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev) + "\n")
    syms = STRAT + RAND + ["TJX"]
    sc = pd.DataFrame(dict(symbol=syms, score=rng.integers(20, 96, len(syms)).astype(float), eligible=[s != "TJX" for s in syms],
                           close=rng.uniform(20, 400, len(syms)).round(2), dollar_vol=rng.uniform(5e7, 2e9, len(syms)).round(0),
                           score_date=days[-2], liq_q=rng.integers(0, 5, len(syms)).astype(float)))
    sc.to_csv(folder / "days" / today / "scores.csv", index=False)
    live = (sc["score"] + rng.integers(-12, 13, len(sc))).clip(0, 100)
    low = -rng.uniform(0, 4, len(sc)).round(2)
    vs = (low + rng.uniform(0, 4.5, len(sc))).round(2)
    status = ["reclaimed" if (lo <= -2.5 and v >= 0) else "dropped, waiting for reclaim" if lo <= -2.5 else "watching" for lo, v in zip(low, vs)]
    scan = pd.DataFrame(dict(as_of_ny="12:31", symbol=sc["symbol"], evening_score=sc["score"], live_score=live, price=sc["close"],
                             day_change_pct=rng.normal(0, 1.5, len(sc)).round(2), vs_vwap_pct=vs, lowest_vs_vwap_pct=low, status=status,
                             reclaim_bar=None, traded=[x in ("ACN", "AIG") for x in sc["symbol"]]))
    scan = scan[scan["symbol"] != "TJX"]
    scan["score_change"] = scan["live_score"] - scan["evening_score"]
    ok, dr, rc = scan["live_score"] >= 70, scan["status"] == "dropped, waiting for reclaim", scan["status"] == "reclaimed"
    scan["traded"] = scan["traded"].map({True: "yes", False: ""})
    scan["to_reclaim_pct"] = (-scan["vs_vwap_pct"]).where(dr).round(2)
    scan["opportunity"] = ""
    scan.loc[ok & ~dr & ~rc, "opportunity"] = "4 high score, no drop yet"
    scan.loc[~ok & (scan["live_score"] >= 60) & dr, "opportunity"] = "3 dropped, score just short"
    scan.loc[ok & dr, "opportunity"] = "2 dropped, buys if it climbs back to VWAP"
    scan.loc[ok & rc & (scan["traded"] != "yes"), "opportunity"] = "1 reclaimed with a high score"
    scan.loc[scan["traded"] == "yes", "opportunity"] = "0 traded today"
    scan.sort_values(["live_score", "evening_score"], ascending=False).to_csv(folder / "days" / today / "scan.csv", index=False)
    # the analyst's go-live gate (made-up numbers, same keys as analysis/latest.json)
    (folder / "analysis").mkdir(exist_ok=True)
    weeks = [dict(week_of=str(w.date()), trades=t, net_usd=n, net_pct=round(n / 1270 * 100, 2))
             for w, t, n in zip(pd.date_range(end=today, periods=3, freq="W-MON"), (3, 2, 1), (14.10, -6.35, 9.20))]
    (folder / "analysis" / "latest.json").write_text(json.dumps(dict(go_live=dict(
        target_min_pct=2, target_max_pct=5, avg_weekly_net_pct=0.44, this_week_net_pct=0.72, weeks=3, min_weeks=8,
        status="too early to judge (3 of 8 weeks)", passed=False, needed_usd_a_week=25.4, random_avg_weekly_net_pct=-0.12,
        history_weekly_pct=0.02, by_week=weeks))))
    return folder


if __name__ == "__main__":
    print(make(Path(sys.argv[1] if len(sys.argv) > 1 else "sample-paper-log")))
