"""Early (descriptive) order-book read on the recorder's live pool files.

Reads paper-log server/orderflow_pool/live/<date>.parquet (1-min bars on the recorder's hot names, with Level 2 depth),
for each signal measures how its value relates to the next 1/5/15 minutes WITHIN each name-day (so a stock's own
trend for the day doesn't count), and what a simple top-fifth / bottom-fifth rule would have made after paying the
quoted spread. Cross-checks: the hourly pattern engine's triggers (book state in the 10 minutes before a trigger vs
the pattern's outcome) and the recorder's reasons for watching each name (news / gap / scanner).

Not a gated test: a handful of sessions on 3-6 names a day. Writes reports/tape/book_read_<last date>.{json,md}.
Usage: python research/autolab/tape/book_read.py [--since 2026-12-09] [--cache /tmp/ofpool]
"""
from __future__ import annotations
import argparse, base64, io, json, subprocess
from pathlib import Path
import numpy as np, pandas as pd

REPO = "apoc101/TRADING-BOT-IBKR"
OUT = Path(__file__).resolve().parents[1] / "reports" / "tape"
SIGNALS = ["depth_imb5", "depth_imb10", "l1_imb", "ofi_norm", "trade_imb", "block_share", "speed", "spread_bps",
           "avg_size", "book_levels"]
HORIZONS = ["fwd_1", "fwd_5", "fwd_15"]


def gh_raw(path: str) -> bytes | None:
    r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/{path}?ref=paper-log", "-H",
                        "Accept: application/vnd.github.raw"], capture_output=True)
    if r.returncode != 0 or r.stdout[:1] == b"{" and b'"Not Found"' in r.stdout[:200]:
        return None
    return r.stdout


def gh_list(path: str) -> list[str]:
    r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/{path}?ref=paper-log", "--jq", ".[].name"],
                       capture_output=True, text=True)
    return r.stdout.split() if r.returncode == 0 else []


def load_live(since: str, cache: Path, folder: str = "live") -> pd.DataFrame:
    (cache / folder).mkdir(parents=True, exist_ok=True)
    frames = []
    for name in gh_list(f"server/orderflow_pool/{folder}"):
        d = name.removesuffix(".parquet")
        if d < since:
            continue
        p = cache / folder / name
        if not p.exists():
            b = gh_raw(f"server/orderflow_pool/{folder}/{name}")
            if b is None:
                continue
            p.write_bytes(b)
        f = pd.read_parquet(p)
        f["date"] = d
        frames.append(f)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def rank_corr_by_nameday(df, sig, hz):
    out = []
    for _, g in df.groupby(["date", "symbol"]):
        x, y = g[sig], g[hz]
        ok = x.notna() & y.notna()
        if ok.sum() < 30 or x[ok].nunique() < 5:
            continue
        out.append(x[ok].rank().corr(y[ok].rank()))
    return np.array(out)


def repeat_check(df, sig, hz):
    """James 11 Dec: compare the newest session with every earlier recorded session. Mean rank corr per date,
    how many dates share the pooled sign, and the newest date against the earlier dates pooled."""
    per = {}
    for d, g in df.groupby("date"):
        rc = rank_corr_by_nameday(g, sig, hz)
        if len(rc):
            per[str(d)] = round(float(np.nanmean(rc)), 3)
    if not per:
        return None
    vals = np.array(list(per.values()))
    sign = np.sign(np.nanmean(vals))
    newest = sorted(per)[-1]
    prior = [v for k, v in per.items() if k != newest]
    return dict(by_date=per, dates_same_sign=int((np.sign(vals) == sign).sum()), dates=int(len(vals)),
                newest=newest, newest_corr=per[newest],
                earlier_mean=round(float(np.mean(prior)), 3) if prior else None,
                newest_agrees=bool(prior) and bool(np.sign(per[newest]) == np.sign(np.mean(prior))))


def quintile_rule(df, sig, hz, n_skip):
    """Within each name-day, past-only quantiles: when the signal is in the top (bottom) fifth of what that name has
    shown so far today, take the next `hz` move (long top / long bottom), one trade per horizon (non-overlapping),
    net of the quoted spread (half-spread in + half out = full spread)."""
    rows = []
    for (d, s), g in df.groupby(["date", "symbol"]):
        g = g.sort_values("bar")
        x, y, sp = g[sig].to_numpy(float), g[hz].to_numpy(float), g["spread_bps"].to_numpy(float) / 1e4
        last = {"hi": -10**9, "lo": -10**9}
        for i in range(30, len(g)):
            past = x[:i][np.isfinite(x[:i])]
            if len(past) < 30 or not np.isfinite(x[i]) or not np.isfinite(y[i]):
                continue
            for side, q, cmp in (("hi", 0.8, np.greater_equal), ("lo", 0.2, np.less_equal)):
                if i - last[side] >= n_skip and cmp(x[i], np.quantile(past, q)):
                    rows.append((d, s, side, y[i], y[i] - (sp[i] if np.isfinite(sp[i]) else 0.0)))
                    last[side] = i
    r = pd.DataFrame(rows, columns=["date", "symbol", "side", "gross", "net"])
    res = {}
    for side in ("hi", "lo"):
        z = r[r.side == side]
        if len(z) == 0:
            continue
        byday = z.groupby(["date", "symbol"]).net.mean()
        res[side] = dict(trades=int(len(z)), gross_pct=round(z.gross.mean() * 100, 3),
                         net_long_pct=round(z.net.mean() * 100, 3),
                         net_short_pct=round((-z.gross - (z.gross - z.net)).mean() * 100, 3),
                         namedays_pos=int((byday > 0).sum()), namedays=int(len(byday)))
    return res


def triggers_xref(df):
    """Book state in the 10 one-minute bars before each hourly trigger on a streamed name, against the pattern's
    1-hour outcome (outcomes.csv). Returns per-pattern rows."""
    rows = []
    for d in sorted(df.date.unique()):
        day = f"intraday_patterns/days/{d}"
        names = gh_list(day)
        oc = gh_raw(f"{day}/outcomes.csv") if "outcomes.csv" in names else None
        outc = pd.read_csv(io.BytesIO(oc)) if oc else pd.DataFrame()
        for n in names:
            if not n.startswith("triggers_"):
                continue
            t = pd.read_csv(io.BytesIO(gh_raw(f"{day}/{n}")))
            t = t[t.symbol.isin(df[df.date == d].symbol.unique())]
            for _, r in t.iterrows():
                g = df[(df.date == d) & (df.symbol == r.symbol) & (df.bar < r.trigger_ns)].sort_values("bar").tail(10)
                if len(g) < 5:
                    continue
                o = outc[(outc.window == r.window) & (outc.symbol == r.symbol)] if len(outc) else outc
                rows.append(dict(date=d, window=int(r.window), symbol=r.symbol, pattern=r.pattern,
                                 direction=int(r.direction), move_pct=r.move_pct,
                                 pre_depth_imb5=g.depth_imb5.mean(), pre_trade_imb=g.trade_imb.mean(),
                                 pre_ofi_norm=g.ofi_norm.mean(), pre_spread_bps=g.spread_bps.mean(),
                                 fwd_1h=float(o.fwd_1h.iloc[0]) if len(o) else np.nan))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="2026-12-09")
    ap.add_argument("--cache", default="/tmp/ofpool")
    a = ap.parse_args()
    df = load_live(a.since, Path(a.cache))
    if df.empty:
        print("no live pool files since", a.since); return
    df = df.sort_values(["date", "symbol", "bar"])
    days = sorted(df.date.unique())
    summary = dict(dates=days, namedays=int(df.groupby(["date", "symbol"]).ngroups), bars=int(len(df)),
                   symbols={d: sorted(df[df.date == d].symbol.unique().tolist()) for d in days},
                   median_spread_bps=round(float(df.spread_bps.median()), 1), signals={})
    for sig in SIGNALS:
        if sig not in df or df[sig].notna().sum() < 100:
            continue
        summary["signals"][sig] = {}
        for hz in HORIZONS:
            rc = rank_corr_by_nameday(df, sig, hz)
            n_skip = int(hz.split("_")[1])
            summary["signals"][sig][hz] = dict(
                namedays=int(len(rc)), mean_rank_corr=round(float(np.nanmean(rc)), 3) if len(rc) else None,
                t=round(float(np.nanmean(rc) / (np.nanstd(rc, ddof=1) / np.sqrt(len(rc)))), 2) if len(rc) > 2 else None,
                rule=quintile_rule(df, sig, hz, n_skip), repeat=repeat_check(df, sig, hz))
    # combo: depth and trade flow agree vs disagree
    agree = (np.sign(df.depth_imb5) == np.sign(df.trade_imb)) & df.depth_imb5.abs().gt(0.2) & df.trade_imb.abs().gt(0.2)
    for name, m in (("book_and_tape_agree", agree), ("book_vs_tape_disagree",
                    (np.sign(df.depth_imb5) != np.sign(df.trade_imb)) & df.depth_imb5.abs().gt(0.2) & df.trade_imb.abs().gt(0.2))):
        z = df[m]
        sgn = np.sign(z.depth_imb5)
        summary[name] = {hz: dict(n=int(z[hz].notna().sum()),
                                  signed_next_pct=round(float((sgn * z[hz]).mean() * 100), 3),
                                  after_spread_pct=round(float((sgn * z[hz] - z.spread_bps / 1e4).mean() * 100), 3))
                         for hz in HORIZONS}
    tx = triggers_xref(df)
    if len(tx):
        tx["book_agrees"] = np.sign(tx.pre_depth_imb5) == np.where(tx.direction == 0, np.nan, tx.direction)
        summary["hourly_triggers"] = dict(
            n=int(len(tx)),
            by_pattern=tx.groupby("pattern").agg(n=("symbol", "size"), fwd_1h=("fwd_1h", "mean"),
                                                 book_agrees=("book_agrees", "mean")).round(4).reset_index().to_dict("records"),
            book_agrees_fwd_1h=round(float(tx[tx.book_agrees].fwd_1h.mean()), 4) if tx.book_agrees.any() else None,
            book_disagrees_fwd_1h=round(float(tx[~tx.book_agrees & (tx.direction != 0)].fwd_1h.mean()), 4)
            if (~tx.book_agrees & (tx.direction != 0)).any() else None)
    # Level 1 on every streamed name (recorder PR 106), with the reason each name was watched
    l1 = load_live(a.since, Path(a.cache), "live_l1")
    if not l1.empty:
        l1 = l1.sort_values(["date", "symbol", "bar"])
        summary["level1"] = dict(namedays=int(l1.groupby(["date", "symbol"]).ngroups),
                                 median_spread_bps=round(float(l1.spread_bps.median()), 1), signals={})
        for sig in ["l1_imb", "ofi_norm", "trade_imb", "spread_bps", "speed", "block_share"]:
            if sig not in l1 or l1[sig].notna().sum() < 500:
                continue
            summary["level1"]["signals"][sig] = {}
            for hz in HORIZONS:
                rc = rank_corr_by_nameday(l1, sig, hz)
                summary["level1"]["signals"][sig][hz] = dict(
                    namedays=int(len(rc)), mean_rank_corr=round(float(np.nanmean(rc)), 3) if len(rc) else None,
                    t=round(float(np.nanmean(rc) / (np.nanstd(rc, ddof=1) / np.sqrt(len(rc)))), 2) if len(rc) > 2 else None,
                    rule=quintile_rule(l1, sig, hz, int(hz.split("_")[1])), repeat=repeat_check(l1, sig, hz))
        if "reasons" in l1:
            r = l1.reasons.astype(str).str.lower()
            groups = {"news": r.str.contains("news"), "gap": r.str.contains("gap"),
                      "scanner_only": r.str.contains("scanner") & ~r.str.contains("news|gap")}
            summary["level1"]["by_reason"] = {}
            for gname, m in groups.items():
                z = l1[m]
                if z.groupby(["date", "symbol"]).ngroups < 3:
                    continue
                rc = rank_corr_by_nameday(z, "l1_imb", "fwd_5")
                rc2 = rank_corr_by_nameday(z, "ofi_norm", "fwd_5")
                summary["level1"]["by_reason"][gname] = dict(
                    namedays=int(z.groupby(["date", "symbol"]).ngroups),
                    median_spread_bps=round(float(z.spread_bps.median()), 1),
                    l1_imb_fwd5_corr=round(float(np.nanmean(rc)), 3) if len(rc) else None,
                    ofi_fwd5_corr=round(float(np.nanmean(rc2)), 3) if len(rc2) else None)
        # tight-spread names only: where costs leave room for a signal to pay
        tight = l1.groupby(["date", "symbol"]).spread_bps.transform("median") <= 20
        if tight.any():
            summary["level1"]["tight_spread_names"] = {
                sig: {hz: quintile_rule(l1[tight], sig, hz, int(hz.split("_")[1])) for hz in HORIZONS}
                for sig in ["l1_imb", "ofi_norm"] if sig in l1}
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"book_read_{days[-1]}.json"
    gp = Path(__file__).with_name("data_gaps.json")
    if gp.exists():
        gaps = json.loads(gp.read_text())
        summary["data_gaps"] = {d: g for d, g in gaps.items() if d in set(map(str, summary.get("dates", [])))} or gaps
    rec = {}                                # recorder's own gap files (PR 118): preferred over data_gaps.json
    for d in summary.get("dates", []):
        b = gh_raw(f"server/orderflow_pool/gaps/{d}.json")
        if b:
            try:
                g = json.loads(b)
                rec[str(d)] = {"rth_coverage_pct": g.get("rth_coverage_pct"), "gaps": g.get("gaps", [])}
            except ValueError:
                pass
    if rec:
        summary["recorder_gaps"] = rec
    p.write_text(json.dumps(summary, indent=1, default=float))
    print(json.dumps(summary, indent=1, default=float)[:6000])


if __name__ == "__main__":
    main()
