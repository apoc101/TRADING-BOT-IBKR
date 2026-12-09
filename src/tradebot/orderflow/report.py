"""Daily tape report: for each hot name, how buying/selling pressure, the book, the spread and tape speed looked,
and what the price did next. Research only; one day is an anecdote, the value is in the pile of days.

Writes ``<day>/tape_report.md`` and ``<day>/tape_report.json`` (both go to R2 with the day) and a copy of the
markdown in ``<root>/reports/<day>.md``.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from tradebot.orderflow import features as F

SIGNALS = ["trade_imb", "ofi_norm", "depth_imb5", "l1_imb", "spread_bps", "speed", "block_share"]


def _fmt(x, pct=False, nd=2):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "-"
    return f"{x * 100:+.{nd}f}%" if pct else f"{x:.{nd}f}"


def signal_table(feat: pd.DataFrame, horizon: str = "fwd_5") -> list[dict]:
    """How each signal lined up with the next move across the hot names: rank correlation, and the average next
    move when the signal was in its top versus bottom fifth (per symbol, so one wild name can't dominate the cut)."""
    rows = []
    for s in SIGNALS:
        if s not in feat or horizon not in feat:
            continue
        d = feat[["symbol", s, horizon]].dropna()
        if len(d) < 30:
            continue
        rc = d[s].rank().corr(d[horizon].rank())
        q = d.groupby("symbol")[s].transform(lambda x: pd.qcut(x.rank(method="first"), 5, labels=False)
                                              if len(x) >= 10 else np.nan)
        top, bot = d.loc[q == 4, horizon].mean(), d.loc[q == 0, horizon].mean()
        rows.append({"signal": s, "bars": int(len(d)), "rank_corr": float(rc), "top_fifth_next": float(top),
                     "bottom_fifth_next": float(bot), "spread": float(top - bot)})
    return rows


def name_summary(d: pd.DataFrame) -> dict:
    d = d.sort_values("bar")
    mid = d["mid"].dropna() if "mid" in d else pd.Series(dtype=float)
    out = {"bars": int(len(d)), "first": str(d["time"].iloc[0]), "last": str(d["time"].iloc[-1])}
    if len(mid) > 1:
        out["move"] = float(mid.iloc[-1] / mid.iloc[0] - 1)
    for c, how in (("n_trades", "sum"), ("trade_vol", "sum"), ("buy_vol", "sum"), ("sell_vol", "sum"),
                   ("spread_bps", "median"), ("speed", "max"), ("max_speed", "max"), ("depth_imb5", "mean"),
                   ("book_levels", "median")):
        if c in d and d[c].notna().any():
            out[c] = float(getattr(d[c], how)())
    if out.get("buy_vol") is not None and out.get("sell_vol") is not None and out["buy_vol"] + out["sell_vol"]:
        out["buy_share"] = out["buy_vol"] / (out["buy_vol"] + out["sell_vol"])
    # the 5 strongest pressure bursts and what followed
    if "trade_imb" in d and "fwd_5" in d:
        b = d[(d["n_trades"].fillna(0) >= 20)].copy() if "n_trades" in d else d.iloc[0:0]
        if len(b):
            b["score"] = b["trade_imb"].abs() * np.log1p(b["trade_vol"])
            out["bursts"] = [{"time": str(r.time)[11:16], "imb": float(r.trade_imb), "trades": int(r.n_trades),
                              "ret": float(r.ret) if pd.notna(r.ret) else None,
                              "next5": float(r.fwd_5) if pd.notna(r.fwd_5) else None}
                             for r in b.nlargest(5, "score").itertuples()]
    return out


def five_minute_table(d: pd.DataFrame) -> pd.DataFrame:
    """Compact 5-minute view of a name for the markdown report."""
    d = d.set_index("time").sort_index()
    agg = {}
    for c, how in (("mid", "last"), ("n_trades", "sum"), ("buy_vol", "sum"), ("sell_vol", "sum"),
                   ("spread_bps", "mean"), ("depth_imb5", "last"), ("ofi_norm", "sum")):
        if c in d:
            agg[c] = how
    t = d.resample("5min").agg(agg)
    t = t[t.get("n_trades", pd.Series(1, index=t.index)).fillna(0) > 0] if "n_trades" in t else t.dropna(how="all")
    if "mid" in t:
        t["ret"] = t["mid"].pct_change()
        t["next"] = t["mid"].shift(-1) / t["mid"] - 1
    if "buy_vol" in t:
        tot = t["buy_vol"] + t["sell_vol"]
        t["buy%"] = np.where(tot > 0, t["buy_vol"] / tot.where(tot > 0, 1), np.nan)
    return t


def build(day_dir: Path | str, feat: pd.DataFrame | None = None, top: int = 8) -> dict:
    day_dir = Path(day_dir)
    if feat is None:
        p = day_dir / "features.parquet"
        feat = pd.read_parquet(p) if p.exists() else F.build(day_dir)
    rep = {"day": day_dir.name, "problems": F.validate(feat), "names": {}, "signals": [], "hot": []}
    if feat.empty:
        return rep
    hot = feat
    if "n_trades" in feat:
        tv = feat.groupby("symbol")["n_trades"].sum()
        rep["hot"] = list(tv[tv > 0].sort_values(ascending=False).index[:top])
        hot = feat[feat["symbol"].isin(rep["hot"])]
    for s in rep["hot"]:
        rep["names"][s] = name_summary(feat[feat["symbol"] == s])
    rep["signals"] = signal_table(hot if len(rep["hot"]) else feat)
    rep["signals_all_l1"] = signal_table(feat[["symbol", "l1_imb", "spread_bps", "fwd_5"]]) if "l1_imb" in feat else []
    rep["coverage"] = {"symbols": int(feat["symbol"].nunique()), "bars": int(len(feat)),
                       "with_trades": len(rep["hot"]),
                       "with_depth": int(feat.loc[feat["book_levels"].notna(), "symbol"].nunique())
                       if "book_levels" in feat else 0}
    try:
        rep["book_sources"] = book_sources(day_dir, rep["hot"])
    except Exception as e:      # a report without the venue line is still a report
        rep["book_sources"] = {"error": f"{type(e).__name__}: {e}"}
    rep["_tables"] = {s: five_minute_table(feat[feat["symbol"] == s]) for s in rep["hot"]}
    return rep


def book_sources(day_dir: Path | str, symbols: list[str]) -> dict:
    """Where each name's Level 2 came from: share of book updates per venue (IBKR market maker code, e.g. NSDQ =
    Nasdaq TotalView/OpenView, IEX), plus the listing exchange when the recorder logged it."""
    import pyarrow.parquet as pq
    day_dir = Path(day_dir)
    files = [day_dir / "depth.parquet"] if (day_dir / "depth.parquet").exists() else []
    files += sorted((day_dir / "depth").glob("part-*.parquet")) if (day_dir / "depth").exists() else []
    out: dict = {}
    if files and symbols:
        d = pd.concat([pq.read_table(f, columns=["symbol", "mm"]).to_pandas() for f in files], ignore_index=True)
        d = d[d["symbol"].isin(symbols)]
        for sym, g in d.groupby("symbol"):
            sh = g["mm"].fillna("?").value_counts(normalize=True)
            out[sym] = {"venues": {k: round(float(v), 3) for k, v in sh.items()}}
    ev = F.load(day_dir, "events")
    if len(ev):
        lst = ev[(ev["kind"] == "listing") & ev["symbol"].isin(symbols)]
        for sym, g in lst.groupby("symbol"):
            out.setdefault(sym, {})["listed"] = g["ref"].iloc[-1]
    return out


def markdown(rep: dict) -> str:
    L = [f"# Tape report {rep['day']}", ""]
    cov = rep.get("coverage", {})
    L.append(f"{cov.get('symbols', 0)} names on Level 1, {cov.get('with_trades', 0)} with tick-by-tick trades, "
             f"{cov.get('with_depth', 0)} with Level 2. One day is an anecdote; the research loop pools days.")
    if rep["problems"]:
        L += ["", "**Data checks:** " + "; ".join(rep["problems"])]
    if rep["signals"]:
        L += ["", "## What lined up with the next 5 minutes (hot names, 1-minute bars)", "",
              "| signal | bars | rank corr | next 5 min, top fifth | bottom fifth | gap |", "|---|---|---|---|---|---|"]
        for r in rep["signals"]:
            L.append(f"| {r['signal']} | {r['bars']} | {r['rank_corr']:+.3f} | {_fmt(r['top_fifth_next'], True)} | "
                     f"{_fmt(r['bottom_fifth_next'], True)} | {_fmt(r['spread'], True)} |")
    for s in rep["hot"]:
        n = rep["names"][s]
        bs = f"{n['buy_share'] * 100:.0f}%" if n.get("buy_share") is not None else "-"
        L += ["", f"## {s}", "",
              f"Move {_fmt(n.get('move'), True)}; {int(n.get('n_trades', 0)):,} prints; buyer-initiated "
              f"{bs} of signed volume; "
              f"median spread {_fmt(n.get('spread_bps'), nd=1)} bps; busiest second {int(n.get('max_speed', 0))} "
              f"prints; mean top-5 book imbalance {_fmt(n.get('depth_imb5'))}."]
        src = rep.get("book_sources", {}).get(s) or {}
        if src.get("venues") or src.get("listed"):
            v = ", ".join(f"{k} {x * 100:.0f}%" for k, x in list(src.get("venues", {}).items())[:6])
            L += ["", f"Level 2 sources{' (listed ' + src['listed'] + ')' if src.get('listed') else ''}: {v or 'none'}."]
        if n.get("bursts"):
            L += ["", "Strongest pressure bursts (1 min): " + "; ".join(
                f"{b['time']} imb {b['imb']:+.2f} ({b['trades']} prints) then {_fmt(b['next5'], True)}"
                for b in n["bursts"])]
        t = rep.get("_tables", {}).get(s)
        if t is not None and len(t):
            L += ["", "| NY time | mid | 5-min move | prints | buy% | spread bps | book imb | next 5 min |",
                  "|---|---|---|---|---|---|---|---|"]
            for ts, r in t.head(60).iterrows():
                L.append(f"| {ts.strftime('%H:%M')} | {_fmt(r.get('mid'))} | {_fmt(r.get('ret'), True)} | "
                         f"{int(r.get('n_trades', 0) or 0)} | {_fmt(r.get('buy%'), True, 0)} | "
                         f"{_fmt(r.get('spread_bps'), nd=1)} | {_fmt(r.get('depth_imb5'))} | {_fmt(r.get('next'), True)} |")
            if len(t) > 60:
                L.append(f"| ... {len(t) - 60} more rows in tape_report.json | | | | | | | |")
    return "\n".join(L) + "\n"


def write(day_dir: Path | str, root: Path | str | None = None, feat: pd.DataFrame | None = None) -> dict:
    day_dir = Path(day_dir)
    rep = build(day_dir, feat)
    md = markdown(rep)
    (day_dir / "tape_report.md").write_text(md)
    tables = rep.pop("_tables", {})
    rep["five_min"] = {s: json.loads(t.reset_index().to_json(orient="records", date_format="iso"))
                       for s, t in tables.items()}
    (day_dir / "tape_report.json").write_text(json.dumps(rep, indent=1, default=str))
    if root is not None:
        (Path(root) / "reports").mkdir(parents=True, exist_ok=True)
        (Path(root) / "reports" / f"{day_dir.name}.md").write_text(md)
    return {"hot": rep["hot"], "problems": rep["problems"], "signals": len(rep["signals"])}
