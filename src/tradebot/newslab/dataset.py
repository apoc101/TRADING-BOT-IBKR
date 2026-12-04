"""Build the news learning dataset: one row per crawler signal, with what was known when the bot first
saw it and what the price did afterwards.

Point-in-time rules, so nothing leaks from the future:
- The clock starts at first_seen_at (when the crawler had it), not at the event's own timestamp.
- The entry is the open of the first 15-minute bar that starts after that, in regular hours; news seen
  outside hours enters at the next session's first bar.
- Market mood uses only bars that had closed before the entry.
Outcomes are measured from that entry to +1 hour, the close, and the closes 1, 3 and 5 sessions later,
raw and against SPY over the same window. Costs (IBKR Tiered plus spread) are a column, not netted in.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

NY = "America/New_York"
HORIZONS = {"d1": 1, "d3": 3, "d5": 5}
OUT = ["r_1h", "r_close", "r_d1", "r_d3", "r_d5"]


def read_signals(state: Path) -> pd.DataFrame:
    """Every stored crawler signal, one row per id, with the raw fields the bot may score on."""
    from tradebot.crawler import news as cn
    rows, seen = [], set()
    for f in sorted((state / "crawler" / "days").glob("*/signals.jsonl")) if (state / "crawler" / "days").exists() else []:
        for line in f.read_text().splitlines():
            try:
                s = json.loads(line)
            except ValueError:
                continue
            if not isinstance(s, dict) or s.get("id") in seen or not s.get("ticker") or not s.get("first_seen_at"):
                continue
            seen.add(s["id"])
            c7, data, ne = s.get("context_7d") or {}, s.get("data") or {}, s.get("next_earnings")
            ne_date = ne.get("date") if isinstance(ne, dict) else ne
            ins = s.get("insider") if isinstance(s.get("insider"), dict) else {}
            rows.append(dict(
                id=s["id"], symbol=str(s["ticker"]).upper(), seen_at=s["first_seen_at"], event_time=s.get("event_time"),
                label=str(s.get("label") or s.get("type") or "unknown").lower().replace("-", " "),     # the feed spells some labels both ways
                type=s.get("type"), source=s.get("source"), trust=s.get("trust"), confirmed=s.get("confirmed"),
                weight=s.get("weight"), warnings="|".join(s.get("warnings") or []), n_warnings=len(s.get("warnings") or []),
                large_cap=s.get("large_cap"), market_cap=s.get("market_cap"), float_bucket=s.get("float_bucket"),
                first_in_7d=c7.get("first_in_7d"), signals_7d=c7.get("signals"), mover_days_7d=c7.get("mover_days"),
                insider_net=ins.get("net") if ins else None, next_earnings=ne_date,
                weak=cn.weak(s), roundup=bool(data.get("roundup")), title=str(s.get("title") or "")[:140]))
    d = pd.DataFrame(rows)
    if len(d):
        d["seen_at"] = pd.to_datetime(d["seen_at"], utc=True, format="ISO8601")
        d = d.sort_values(["seen_at", "id"]).reset_index(drop=True)
    return d


def sessions(calendar: list[dict]) -> pd.DataFrame:
    """Alpaca's calendar rows as open/close times in UTC, one per trading day."""
    c = pd.DataFrame(calendar)
    c["open"] = pd.to_datetime(c["date"] + " " + c["open"]).dt.tz_localize(NY).dt.tz_convert("UTC")
    c["close"] = pd.to_datetime(c["date"] + " " + c["close"]).dt.tz_localize(NY).dt.tz_convert("UTC")
    return c[["date", "open", "close"]].reset_index(drop=True)


def entry_slot(seen_at: pd.Timestamp, ses: pd.DataFrame, last_entry_before_close_min: int = 30) -> tuple[int, pd.Timestamp] | None:
    """(session index, start of the first 15-minute bar after the news was seen), or None if no session is known yet."""
    for i, s in ses.iterrows():
        if seen_at >= s["close"] - pd.Timedelta(minutes=last_entry_before_close_min):
            continue
        if seen_at < s["open"]:
            return i, s["open"]
        k = int((seen_at - s["open"]) / pd.Timedelta(minutes=15)) + 1
        return i, s["open"] + k * pd.Timedelta(minutes=15)
    return None


def _ret(a, b):
    return None if a is None or b is None or not a or pd.isna(a) or pd.isna(b) else float(b) / float(a) - 1


def outcomes(sig: pd.DataFrame, bars15: pd.DataFrame, daily: pd.DataFrame, ses: pd.DataFrame, cost_of) -> pd.DataFrame:
    """Add the entry, the market mood at the entry and the outcomes to each signal row.

    bars15 / daily: rows symbol, t (UTC), o, h, l, c, v, including SPY. cost_of(price) -> round-trip cost (fraction).
    """
    b15 = {s: g.set_index("t").sort_index() for s, g in bars15.groupby("symbol")}
    dly = {}
    for s, g in daily.groupby("symbol"):
        g = g.assign(date=g["t"].dt.tz_convert(NY).dt.date.astype(str)).drop_duplicates("date").set_index("date").sort_index()
        dly[s] = g
    spy15, spyd = b15.get("SPY"), dly.get("SPY")
    dates = list(ses["date"])
    out = []
    for r in sig.itertuples(index=False):
        row = r._asdict()
        row.update(entry_date=None, entry_time=None, entry_price=None, seen_in_hours=None, cost_pct=None, dollar_vol_m=None,
                   spy_day_pct=None, spy_5d_pct=None, spy_vs_20d_pct=None, spy_vol_10d_pct=None, days_to_earnings=None,
                   run_up=None, drawdown=None, **{k: None for k in OUT}, **{"x" + k[1:]: None for k in OUT})
        slot = entry_slot(r.seen_at, ses)
        g = b15.get(r.symbol)
        if slot is None or g is None or spy15 is None or spyd is None:
            out.append(row)
            continue
        i, t0 = slot
        day, close_t = dates[i], ses.loc[i, "close"]
        today = g[(g.index >= t0) & (g.index < close_t)]
        if today.empty or today.index[0] - t0 > pd.Timedelta(minutes=30):        # no trade near the entry: can't be bought there
            out.append(row)
            continue
        t_in = today.index[0]
        px = float(today["o"].iloc[0])
        spy_today = spy15[(spy15.index >= t_in) & (spy15.index < close_t)]
        spy_px = float(spy_today["o"].iloc[0]) if len(spy_today) else None
        row.update(entry_date=day, entry_time=t_in.tz_convert(NY).strftime("%H:%M"), entry_price=px, seen_in_hours=bool(r.seen_at >= ses.loc[i, "open"]),
                   cost_pct=round(cost_of(px) * 100, 4), run_up=round(float(today["h"].max()) / px - 1, 5), drawdown=round(float(today["l"].min()) / px - 1, 5))
        # market mood, from bars closed before the entry
        prev = spyd[spyd.index < day]
        if len(prev) >= 1 and spy_px:
            c = prev["c"].astype(float)
            row["spy_day_pct"] = round((spy_px / c.iloc[-1] - 1) * 100, 3)
            if len(c) >= 6:
                row["spy_5d_pct"] = round((c.iloc[-1] / c.iloc[-6] - 1) * 100, 3)
            if len(c) >= 20:
                row["spy_vs_20d_pct"] = round((c.iloc[-1] / c.iloc[-20:].mean() - 1) * 100, 3)
            if len(c) >= 11:
                row["spy_vol_10d_pct"] = round(float(np.log(c).diff().iloc[-10:].std() * np.sqrt(252) * 100), 2)
        own = dly.get(r.symbol)
        if own is not None:
            p = own[own.index < day].tail(20)
            if len(p):
                row["dollar_vol_m"] = round(float((p["c"].astype(float) * p["v"].astype(float)).mean()) / 1e6, 2)
        if r.next_earnings and not pd.isna(r.next_earnings):
            try:
                row["days_to_earnings"] = int((pd.Timestamp(str(r.next_earnings)[:10]) - pd.Timestamp(day)).days)
            except (ValueError, TypeError):
                pass
        # outcomes
        ends = {}
        h1 = today[today.index >= t_in + pd.Timedelta(minutes=45)]                # the bar that closes one hour after the entry
        if len(h1):
            ends["r_1h"] = (float(h1["c"].iloc[0]), h1.index[0] + pd.Timedelta(minutes=15))
        ends["r_close"] = (float(today["c"].iloc[-1]), close_t)
        for k, n in HORIZONS.items():
            if i + n < len(dates) and own is not None and dates[i + n] in own.index and dates[i + n] in spyd.index:
                p_end = float(own.loc[dates[i + n], "c"])
                ends["r_" + k] = (p_end, None)
                row["x_" + k] = None if not spy_px else round(_ret(px, p_end) - _ret(spy_px, float(spyd.loc[dates[i + n], "c"])), 5)
        for k, (p_end, t_end) in ends.items():
            row[k] = round(_ret(px, p_end), 5)
            if t_end is not None and spy_px:
                s_end = spy15[spy15.index < t_end]
                if len(s_end):
                    row["x" + k[1:]] = round(row[k] - _ret(spy_px, float(s_end["c"].iloc[-1])), 5)
        out.append(row)
    return pd.DataFrame(out)


def tradable(d: pd.DataFrame, min_price: float = 5.0, min_dollar_vol_m: float = 10.0) -> pd.Series:
    """Rows inside the bot's own universe: $1bn+ company, price and liquidity floors (rulebook)."""
    return (d["large_cap"].astype(str) == "True") & (pd.to_numeric(d["entry_price"], errors="coerce") >= min_price) & \
           (pd.to_numeric(d["dollar_vol_m"], errors="coerce") >= min_dollar_vol_m)


def by_label(d: pd.DataFrame, min_n: int = 30, shrink_k: int = 30) -> list[dict]:
    """Average result after the news, per news type, against SPY. One event per stock per day and label,
    so a burst of repeats is not counted as many independent results. 'shrunk' pulls small samples toward zero."""
    d = d[d["entry_price"].notna() & (d["weak"].isna() | (d["weak"] == ""))].copy()
    if d.empty:
        return []
    d = d.sort_values("seen_at").drop_duplicates(["symbol", "entry_date", "label"])
    out = []
    for lab, g in d.groupby("label"):
        row = dict(label=lab, events=int(len(g)), stocks=int(g["symbol"].nunique()), days=int(g["entry_date"].nunique()))
        for k in ("x_close", "x_d1", "x_d5"):
            x = pd.to_numeric(g[k], errors="coerce").dropna()
            n = len(x)
            m = float(x.mean()) * 100 if n else None
            se = float(x.std(ddof=1)) / np.sqrt(n) * 100 if n > 1 else None
            row[k] = dict(n=n, avg_pct=None if m is None else round(m, 3), win_pct=round(float((x > 0).mean()) * 100, 1) if n else None,
                          t=round(m / se, 2) if se else None, shrunk_pct=None if m is None else round(m * n / (n + shrink_k), 3))
        row["avg_cost_pct"] = round(float(pd.to_numeric(g["cost_pct"], errors="coerce").mean()), 3)
        row["enough"] = row["x_d1"]["n"] >= min_n
        out.append(row)
    return sorted(out, key=lambda r: -r["events"])
