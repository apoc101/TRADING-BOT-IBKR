"""Order-flow features: turn one recorded day (L1, tick-by-tick trades and quotes, Level 2 depth) into bars.

Research only. Output is one row per symbol per bar (default 60 s), written to ``<day>/features.parquet``:

  From Level 1 (every streamed name)
    mid, spread_bps (mean), l1_imb (mean (bid_size - ask_size) / (bid_size + ask_size)), l1_updates, volume (bar)
  From tick-by-tick trades (the hot names)
    n_trades, trade_vol, buy_vol, sell_vol, trade_imb ((buy - sell) / (buy + sell)), vwap, avg_size,
    block_share (share of volume in prints worth >= ``block_usd``), speed (trades a second), max_speed (busiest second)
    Each print is signed with the quote rule against the last bid/ask received before it (tick-by-tick quotes,
    else Level 1), then the tick rule when it printed at the mid (Lee-Ready).
  From tick-by-tick quotes
    ofi (Cont-Kukanov-Stoikov order-flow imbalance, summed over the bar, in shares), ofi_norm (ofi / mean top size),
    quote_updates
  From Level 2 (book rebuilt from IBKR's insert/update/delete messages, read at each bar end)
    bid_depth5, ask_depth5, depth_imb5, depth_imb10, book_levels
  Labels (what came next, from the mid): ret (this bar), fwd_1, fwd_5, fwd_15 (log returns, bars ahead)

Timestamps: Level 1 and depth rows carry the time the recorder received them. Tick-by-tick rows carry the exchange
time (whole seconds from IBKR) plus ``recv_ts``; ordering uses ``recv_ts`` when present so trades and quotes line up.
The same functions read the historical backfill (``history/``), where only whole-second times exist.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

from tradebot.orderflow.store import STREAMS

NS = 1_000_000_000


def load(day_dir: Path | str, stream: str) -> pd.DataFrame:
    """One stream of one day: the compacted file plus any part files not yet compacted."""
    import pyarrow.parquet as pq
    day_dir = Path(day_dir)
    files = [day_dir / f"{stream}.parquet"] if (day_dir / f"{stream}.parquet").exists() else []
    if (day_dir / stream).exists():
        files += sorted((day_dir / stream).glob("part-*.parquet"))
    if not files:
        return pd.DataFrame({n: pd.Series(dtype="object" if t == "string" else t) for n, t in STREAMS[stream]})
    df = pd.concat([pq.read_table(f).to_pandas() for f in files], ignore_index=True)
    return df.sort_values("ts", kind="stable").reset_index(drop=True)


def _order_ts(df: pd.DataFrame) -> pd.Series:
    if "recv_ts" in df and df["recv_ts"].notna().any():
        return df["recv_ts"].where(df["recv_ts"].notna() & (df["recv_ts"] > 0), df["ts"]).astype("int64")
    return df["ts"].astype("int64")


def bbo_frame(l1: pd.DataFrame, quotes: pd.DataFrame) -> pd.DataFrame:
    """Best bid/offer through the day per symbol: tick-by-tick quotes where the symbol has them, else Level 1."""
    parts = []
    qsyms = set(quotes["symbol"].unique()) if len(quotes) else set()
    if len(quotes):
        q = quotes[["symbol", "bid", "ask", "bid_size", "ask_size"]].copy()
        q["t"] = _order_ts(quotes)
        parts.append(q)
    if len(l1):
        l = l1[~l1["symbol"].isin(qsyms)][["symbol", "bid", "ask", "bid_size", "ask_size"]].copy()
        l["t"] = l1.loc[l.index, "ts"].astype("int64")
        parts.append(l)
    if not parts:
        return pd.DataFrame(columns=["t", "symbol", "bid", "ask", "bid_size", "ask_size"])
    b = pd.concat(parts, ignore_index=True)
    b = b[(b["bid"] > 0) & (b["ask"] > 0) & (b["ask"] >= b["bid"])]
    return b.sort_values("t", kind="stable").reset_index(drop=True)


def sign_trades(trades: pd.DataFrame, bbo: pd.DataFrame) -> pd.DataFrame:
    """Add t, bid, ask and side (+1 buyer-initiated, -1 seller-initiated, 0 unknown) to each print."""
    if trades.empty:
        return trades.assign(t=pd.Series(dtype="int64"), bid=np.nan, ask=np.nan, side=pd.Series(dtype="int8"))
    tr = trades.copy()
    tr["t"] = _order_ts(tr)
    tr = tr.sort_values("t", kind="stable")
    if len(bbo):
        b = bbo[["t", "symbol", "bid", "ask"]].sort_values("t", kind="stable")
        tr = pd.merge_asof(tr, b, on="t", by="symbol", direction="backward", allow_exact_matches=False)
    else:
        tr["bid"], tr["ask"] = np.nan, np.nan
    p, bid, ask = tr["price"].to_numpy(float), tr["bid"].to_numpy(float), tr["ask"].to_numpy(float)
    mid = (bid + ask) / 2
    side = np.zeros(len(tr), dtype=np.int8)
    ok = ~np.isnan(mid)
    side[ok & (p >= ask)] = 1
    side[ok & (p <= bid)] = -1
    inside = ok & (p > bid) & (p < ask)
    side[inside & (p > mid)] = 1
    side[inside & (p < mid)] = -1
    tr["side"] = side
    # tick rule for prints at the mid or with no quote: compare with the last different price of the same symbol
    tick = np.sign(tr.groupby("symbol")["price"].diff()).replace(0, np.nan)
    tick = tick.groupby(tr["symbol"]).ffill().fillna(0).astype(np.int8)
    tr["side"] = np.where(tr["side"] == 0, tick, tr["side"]).astype(np.int8)
    return tr.reset_index(drop=True)


def cont_ofi(q: pd.DataFrame) -> pd.Series:
    """Order-flow imbalance per quote update (Cont, Kukanov & Stoikov 2014), per symbol, in shares."""
    q = q.sort_values("t", kind="stable")
    g = q.groupby("symbol")
    pb, pa = g["bid"].shift(), g["ask"].shift()
    sb, sa = g["bid_size"].shift(), g["ask_size"].shift()
    e = (q["bid_size"].where(q["bid"] >= pb, 0) - sb.where(q["bid"] <= pb, 0)
         - q["ask_size"].where(q["ask"] <= pa, 0) + sa.where(q["ask"] >= pa, 0))
    return e.where(pb.notna(), 0).fillna(0)


def book_snapshots(depth: pd.DataFrame, bar_ns: int) -> pd.DataFrame:
    """Rebuild each symbol's book from position-based messages and read it at every bar end that had messages.

    IBKR: op 0 inserts at ``position`` (rows below move down), 1 updates it, 2 deletes it (rows below move up).
    side 0 = ask, 1 = bid.
    """
    out = []
    if depth.empty:
        return pd.DataFrame(columns=["symbol", "bar", "bid_depth5", "ask_depth5", "depth_imb5", "depth_imb10",
                                     "book_levels"])
    for sym, d in depth.sort_values("ts", kind="stable").groupby("symbol", sort=False):
        book = {0: [], 1: []}
        bars = (d["ts"].to_numpy("int64") // bar_ns) * bar_ns
        pos, op, side = d["position"].to_numpy(int), d["op"].to_numpy(int), d["side"].to_numpy(int)
        price, size = d["price"].to_numpy(float), d["size"].to_numpy(float)
        n = len(d)
        for i in range(n):
            lv = book[side[i]]
            k = pos[i]
            if op[i] == 0:
                lv.insert(min(k, len(lv)), (price[i], size[i]))
            elif op[i] == 1:
                if k < len(lv):
                    lv[k] = (price[i], size[i])
                else:
                    lv.append((price[i], size[i]))
            elif op[i] == 2 and k < len(lv):
                lv.pop(k)
            if i == n - 1 or bars[i + 1] != bars[i]:
                b5 = sum(s for _, s in book[1][:5])
                a5 = sum(s for _, s in book[0][:5])
                b10 = sum(s for _, s in book[1][:10])
                a10 = sum(s for _, s in book[0][:10])
                out.append((sym, bars[i], b5, a5, (b5 - a5) / (b5 + a5) if b5 + a5 else np.nan,
                            (b10 - a10) / (b10 + a10) if b10 + a10 else np.nan, len(book[0]) + len(book[1])))
    return pd.DataFrame(out, columns=["symbol", "bar", "bid_depth5", "ask_depth5", "depth_imb5", "depth_imb10",
                                      "book_levels"])


def _safe_div(a, b):
    return np.where(b != 0, a / np.where(b == 0, 1, b), np.nan)


def build(day_dir: Path | str, bar_seconds: int = 60, block_usd: float = 10_000.0,
          horizons: tuple[int, ...] = (1, 5, 15)) -> pd.DataFrame:
    """All features for one recorded day, one row per (symbol, bar). ``bar`` is the bar start, ns UTC."""
    day_dir = Path(day_dir)
    bar_ns = int(bar_seconds * NS)
    l1, trades, quotes, depth = (load(day_dir, s) for s in ("l1", "trades", "quotes", "depth"))
    frames = []

    if len(l1):
        x = l1[(l1["bid"] > 0) & (l1["ask"] > 0)].copy()
        x["bar"] = (x["ts"].astype("int64") // bar_ns) * bar_ns
        x["mid"] = (x["bid"] + x["ask"]) / 2
        x["spread_bps"] = (x["ask"] - x["bid"]) / x["mid"] * 1e4
        x["l1_imb"] = _safe_div((x["bid_size"] - x["ask_size"]).to_numpy(float),
                                (x["bid_size"] + x["ask_size"]).to_numpy(float))
        g = x.groupby(["symbol", "bar"])
        f = g.agg(mid=("mid", "last"), spread_bps=("spread_bps", "mean"), l1_imb=("l1_imb", "mean"),
                  l1_updates=("mid", "size"), cum_volume=("volume", "max"))
        # IBKR's day volume is cumulative (in round lots for some feeds): the bar's volume is the change
        f["volume"] = f.groupby(level="symbol")["cum_volume"].diff().clip(lower=0)
        frames.append(f.drop(columns="cum_volume"))

    bbo = bbo_frame(l1, quotes)
    if len(trades):
        tr = sign_trades(trades, bbo)
        tr["bar"] = (tr["t"] // bar_ns) * bar_ns
        tr["notional"] = tr["price"] * tr["size"]
        tr["buy"] = np.where(tr["side"] > 0, tr["size"], 0.0)
        tr["sell"] = np.where(tr["side"] < 0, tr["size"], 0.0)
        tr["block"] = np.where(tr["notional"] >= block_usd, tr["size"], 0.0)
        tr["sec"] = tr["ts"] // NS
        g = tr.groupby(["symbol", "bar"])
        f = g.agg(last_px=("price", "last"), n_trades=("size", "size"), trade_vol=("size", "sum"), buy_vol=("buy", "sum"),
                  sell_vol=("sell", "sum"), notional=("notional", "sum"), block=("block", "sum"))
        f["trade_imb"] = _safe_div((f["buy_vol"] - f["sell_vol"]).to_numpy(float),
                                   (f["buy_vol"] + f["sell_vol"]).to_numpy(float))
        f["vwap"] = _safe_div(f["notional"].to_numpy(float), f["trade_vol"].to_numpy(float))
        f["avg_size"] = _safe_div(f["trade_vol"].to_numpy(float), f["n_trades"].to_numpy(float))
        f["block_share"] = _safe_div(f["block"].to_numpy(float), f["trade_vol"].to_numpy(float))
        f["speed"] = f["n_trades"] / bar_seconds
        f["max_speed"] = tr.groupby(["symbol", "bar", "sec"]).size().groupby(level=["symbol", "bar"]).max()
        frames.append(f.drop(columns=["notional", "block"]))

    if len(quotes):
        q = quotes.copy()
        q["t"] = _order_ts(q)
        q = q[(q["bid"] > 0) & (q["ask"] > 0)]
        q["ofi"] = cont_ofi(q)
        q["top"] = (q["bid_size"] + q["ask_size"]) / 2
        q["bar"] = (q["t"] // bar_ns) * bar_ns
        q["qmid"] = (q["bid"] + q["ask"]) / 2
        g = q.groupby(["symbol", "bar"])
        q["qspread_bps"] = (q["ask"] - q["bid"]) / q["qmid"] * 1e4
        f = g.agg(ofi=("ofi", "sum"), top=("top", "mean"), quote_updates=("ofi", "size"), qmid=("qmid", "last"),
                  qspread_bps=("qspread_bps", "median"))
        f["ofi_norm"] = _safe_div(f["ofi"].to_numpy(float), f["top"].to_numpy(float))
        frames.append(f.drop(columns="top"))

    if len(depth):
        frames.append(book_snapshots(depth, bar_ns).set_index(["symbol", "bar"]))

    if not frames:
        return pd.DataFrame()
    feat = pd.concat(frames, axis=1).sort_index()
    # the historical backfill has no Level 1: take the mid from tick-by-tick quotes, else the last print
    if "mid" not in feat:
        feat["mid"] = np.nan
    for c in ("qmid", "last_px"):
        if c in feat:
            feat["mid"] = feat["mid"].fillna(feat[c])
    feat = feat.drop(columns=[c for c in ("qmid", "last_px") if c in feat])
    # no Level 1 (backfill): the quoted spread comes from the tick-by-tick quotes (median per bar)
    if "qspread_bps" in feat:
        if "spread_bps" not in feat:
            feat["spread_bps"] = np.nan
        feat["spread_bps"] = feat["spread_bps"].fillna(feat["qspread_bps"])
    # book state carries forward between messages, so fill depth columns forward within each symbol
    for c in ("bid_depth5", "ask_depth5", "depth_imb5", "depth_imb10", "book_levels"):
        if c in feat:
            feat[c] = feat.groupby(level="symbol")[c].ffill()
    feat = _labels(feat.reset_index(), bar_ns, horizons)
    feat.insert(2, "time", pd.to_datetime(feat["bar"], utc=True).dt.tz_convert("America/New_York"))
    return feat


def _labels(feat: pd.DataFrame, bar_ns: int, horizons) -> pd.DataFrame:
    """Return of this bar and the next h bars, from the mid on a regular bar grid (gaps forward-filled)."""
    if "mid" not in feat:
        for h in horizons:
            feat[f"fwd_{h}"] = np.nan
        feat["ret"] = np.nan
        return feat
    out = []
    for sym, d in feat.groupby("symbol", sort=False):
        d = d.set_index("bar").sort_index()
        grid = np.arange(d.index.min(), d.index.max() + bar_ns, bar_ns)
        mid = d["mid"].reindex(grid).ffill()
        lm = np.log(mid.where(mid > 0))
        lab = pd.DataFrame({"ret": lm.diff()}, index=grid)
        for h in horizons:
            lab[f"fwd_{h}"] = lm.shift(-h) - lm
        out.append(d.join(lab).reset_index().rename(columns={"index": "bar"}))
    return pd.concat(out, ignore_index=True)


def write(day_dir: Path | str, bar_seconds: int = 60, **kw) -> dict:
    """Build and save ``features.parquet`` for a day. Returns a short summary."""
    day_dir = Path(day_dir)
    f = build(day_dir, bar_seconds, **kw)
    if f.empty:
        return {"rows": 0}
    f.to_parquet(day_dir / "features.parquet", compression="zstd", index=False)
    return {"rows": len(f), "symbols": int(f["symbol"].nunique()),
            "with_trades": int(f.loc[f.get("n_trades", pd.Series(dtype=float)).notna(), "symbol"].nunique())
            if "n_trades" in f else 0,
            "with_depth": int(f.loc[f["book_levels"].notna(), "symbol"].nunique()) if "book_levels" in f else 0}


def validate(feat: pd.DataFrame) -> list[str]:
    """Sanity checks on a built day. Returns human-readable problems (empty list = looks right)."""
    probs = []
    if feat.empty:
        return ["no feature rows"]
    if "spread_bps" in feat and (feat["spread_bps"] < 0).any():
        probs.append("negative spreads")
    if "trade_imb" in feat:
        ti = feat["trade_imb"].dropna()
        if len(ti) and ((ti < -1.0001) | (ti > 1.0001)).any():
            probs.append("trade imbalance outside [-1, 1]")
        signed = (feat["buy_vol"] + feat["sell_vol"]).sum()
        tot = feat["trade_vol"].sum()
        if tot and signed / tot < 0.8:
            probs.append(f"only {signed / tot:.0%} of traded volume could be signed buy/sell")
    if "depth_imb5" in feat:
        di = feat["depth_imb5"].dropna()
        if len(di) and ((di < -1.0001) | (di > 1.0001)).any():
            probs.append("depth imbalance outside [-1, 1]")
    if "fwd_5" in feat and feat["fwd_5"].abs().max() > math.log(3):
        probs.append("a 5-bar move over 200%: check for bad prints")
    return probs
