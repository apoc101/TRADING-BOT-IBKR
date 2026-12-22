"""Order-flow toxicity (VPIN) on the recorder's tick backfill: backlog B166 = GitHub sweep G2026-12-21-2.

Source: Easley, Lopez de Prado and O'Hara 2012, 'Flow toxicity and liquidity in a high-frequency world'. Data: the
shared pool paper-log server/orderflow_pool/backfill/<date>.parquet (1-minute bars 09:30-10:30 New York with buy and
sell volume split by the recorder's quote/tick rule; quoted spread recorded to 10:00). Gap picks only, sessions
before the locked holdout (2025-12-01); later sessions are never read here.

The rule, fixed on 22 Dec 2026 before any result was looked at:
  * volume buckets of BUCKET_SHARE (1/15) of the name's first FIRST (10) minutes of volume. The backlog line said
    1/50 of the whole 09:30-10:30 volume, which is only known at 10:30, so that would have looked ahead; the first
    ten minutes are known when the first reading is taken. A minute's buy and sell volume is spread over the buckets
    it fills in proportion.
  * VPIN at the end of a minute = mean |buy - sell| / bucket size over the last WINDOW (20) full buckets.
  * signal: minute 10 or later, VPIN in the top fifth of this name-day's readings SO FAR (5+ earlier readings; the
    backlog line said 'of the name-day's own readings', which also looked ahead), and the sign of the last 5
    minutes' trade imbalance gives the side: negative = short, positive = long.
  * trade: enter at that minute's mid, leave 15 minutes later at the mid, pay the recorded spread once (half each
    way) plus Tiered fees on a $600 stake each way; one trade per stock at a time. Minutes with no recorded spread
    are not traded (no invented costs), so in practice entries fall between 09:40 and 10:00.
  * judged per side against RANDOM_DRAWS sets of random tradeable minutes on the same name-days (same count and
    side), and by date.

Bar to clear, per side (same pass mark as the daily loop): 100+ trades, net +0.5% a trade or better, positive in
both halves of the dates, t by day of 2+, and better than 95% of the random sets. A side that clears it is a WATCH
to confirm on live sessions, never a PROPOSE: the sample is one hour of the day in a few months of gap names.
Each side counts as one trial.

    python research/autolab/tape/vpin_gate.py --backfill /tmp/pool_bf          # refuses under MIN_NAMEDAYS
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "reports" / "tape"
HOLDOUT_FROM = "2025-12-01"
MIN_NAMEDAYS = 300
FIRST, BUCKET_SHARE, WINDOW, HOLD, TOP, MIN_READINGS = 10, 1 / 15, 20, 15, 0.8, 5
STAKE, RANDOM_DRAWS = 600.0, 500
PASS_NET, PASS_TRADES, PASS_T, PASS_RANDOM = 0.005, 100, 2.0, 0.95


def fee(px, stake=STAKE):
    """Tiered commission + exchange fee, one side, as a fraction of the stake."""
    sh = max(1.0, np.floor(stake / px))
    val = sh * px
    return (min(max(0.35, 0.0035 * sh), 0.01 * val) + 0.0032 * sh) / val


def vpin_series(buy, sell, first=FIRST, share=BUCKET_SHARE, window=WINDOW):
    """VPIN at the end of each minute of one name-day (NaN until `first` minutes and `window` full buckets exist).
    buy, sell: per-minute volumes in time order. Uses nothing after the minute it is read at."""
    buy = np.nan_to_num(np.asarray(buy, float))
    sell = np.nan_to_num(np.asarray(sell, float))
    out = np.full(len(buy), np.nan)
    if len(buy) < first:
        return out
    size = (buy[:first] + sell[:first]).sum() * share
    if not size > 0:
        return out
    done = []                                   # |buy - sell| / size of each full bucket, in order
    fill_b = fill_s = 0.0
    for t in range(len(buy)):
        b, s = buy[t], sell[t]
        v = b + s
        while v > 0:
            room = size - (fill_b + fill_s)
            take = min(room, v)
            fill_b += b * take / v
            fill_s += s * take / v
            b, s, v = b * (1 - take / v), s * (1 - take / v), v - take
            if size - (fill_b + fill_s) <= 1e-9 * size:
                done.append(abs(fill_b - fill_s) / size)
                fill_b = fill_s = 0.0
        if t >= first - 1 and len(done) >= window:
            out[t] = float(np.mean(done[-window:]))
    return out


def _rank_so_far(x, min_earlier=MIN_READINGS):
    """Share of EARLIER finite readings at or below each reading (NaN with fewer than `min_earlier`)."""
    out = np.full(len(x), np.nan)
    seen = []
    for i, v in enumerate(x):
        if np.isfinite(v):
            if len(seen) >= min_earlier:
                out[i] = float(np.mean(np.asarray(seen) <= v))
            seen.append(v)
    return out


def features(df: pd.DataFrame) -> pd.DataFrame:
    """Add minute, vpin, vpin_q (rank so far) and imb5 (last 5 minutes' trade imbalance) to the pooled bars."""
    df = df.sort_values(["date", "symbol", "bar"]).reset_index(drop=True)
    ny = pd.to_datetime(df["bar"], utc=True).dt.tz_convert("America/New_York")
    df["minute"] = ny.dt.hour * 60 + ny.dt.minute - 570
    df["vpin"] = np.nan
    df["vpin_q"] = np.nan
    df["imb5"] = np.nan
    for _, idx in df.groupby(["date", "symbol"]).indices.items():
        g = df.iloc[idx]
        k = g["minute"].to_numpy()
        if k.min() != 0 or len(k) < FIRST or not np.array_equal(k[:FIRST], np.arange(FIRST)):
            continue                                            # need the whole first ten minutes
        b, s = g["buy_vol"].to_numpy(float), g["sell_vol"].to_numpy(float)
        v = vpin_series(b, s)
        bb = pd.Series(np.nan_to_num(b)).rolling(5, min_periods=5).sum().to_numpy()
        ss = pd.Series(np.nan_to_num(s)).rolling(5, min_periods=5).sum().to_numpy()
        with np.errstate(invalid="ignore", divide="ignore"):
            imb = np.where(bb + ss > 0, (bb - ss) / (bb + ss), np.nan)
        df.iloc[idx, df.columns.get_loc("vpin")] = v
        df.iloc[idx, df.columns.get_loc("vpin_q")] = _rank_so_far(v)
        df.iloc[idx, df.columns.get_loc("imb5")] = imb
    return df


def _trade(df, rows, side):
    """Walk candidate rows in order, one trade per stock at a time. Returns net, gross, dates."""
    nets, gross, dates, busy = [], [], [], {}
    for i in rows:
        key = (df.at[i, "date"], df.at[i, "symbol"])
        if busy.get(key, -1) > df.at[i, "minute"]:
            continue
        busy[key] = df.at[i, "minute"] + HOLD
        gr = side * df.at[i, f"fwd_{HOLD}"]
        nets.append(gr - df.at[i, "spread_bps"] / 1e4 - 2 * fee(df.at[i, "mid"]))
        gross.append(gr)
        dates.append(df.at[i, "date"])
    return np.asarray(nets), np.asarray(gross), np.asarray(dates)


def _summary(nets, gross, dates):
    out = {"trades": int(len(nets))}
    if len(nets):
        d = pd.Series(nets).groupby(dates).mean().sort_index()
        half = len(d) // 2
        out.update(net_pct=round(100 * float(nets.mean()), 3), gross_pct=round(100 * float(gross.mean()), 3),
                   win=round(float((nets > 0).mean()), 3), days=int(len(d)), days_pos=int((d > 0).sum()),
                   t_by_day=round(float(d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))), 2) if len(d) > 2 else None,
                   first_half_pct=round(100 * float(d.iloc[:half].mean()), 3) if half else None,
                   second_half_pct=round(100 * float(d.iloc[half:].mean()), 3) if half else None)
    return out


def run(df: pd.DataFrame, draws: int = RANDOM_DRAWS, seed: int = 20261222) -> dict:
    df = features(df)
    ok = (df["minute"] >= FIRST) & df[f"fwd_{HOLD}"].notna() & df["spread_bps"].notna() & (df["mid"] > 0)
    rng = np.random.default_rng(seed)
    out = {}
    for name, side in (("tape_vpin_long_15", 1), ("tape_vpin_short_15", -1)):
        sig = ok & (df["vpin_q"] >= TOP) & ((df["imb5"] > 0) if side == 1 else (df["imb5"] < 0))
        nets, gross, dates = _trade(df, np.flatnonzero(sig.to_numpy()), side)
        res = _summary(nets, gross, dates)
        beat = None
        if len(nets):
            # random tradeable minutes on the name-days the rule traded, same number per name-day, same side
            sig_idx = np.flatnonzero(sig.to_numpy())
            per = pd.Series(1, index=pd.MultiIndex.from_arrays([df["date"].to_numpy()[sig_idx],
                                                               df["symbol"].to_numpy()[sig_idx]])).groupby(level=[0, 1]).size()
            pools = {key: np.flatnonzero((ok & (df["date"] == key[0]) & (df["symbol"] == key[1])).to_numpy())
                     for key in per.index}
            rnd = []
            for _ in range(draws):
                pick = np.sort(np.concatenate([rng.choice(pools[k], size=min(int(n), len(pools[k])), replace=False)
                                               for k, n in per.items()]))
                r, _, _ = _trade(df, pick, side)
                rnd.append(r.mean() if len(r) else np.nan)
            rnd = np.asarray(rnd)
            beat = float(np.nanmean(nets.mean() > rnd))
            res.update(random_net_pct=round(100 * float(np.nanmean(rnd)), 3), beats_random=round(beat, 3))
        res["pass"] = bool(res["trades"] >= PASS_TRADES and nets.mean() >= PASS_NET
                           and (res.get("first_half_pct") or -1) > 0 and (res.get("second_half_pct") or -1) > 0
                           and (res.get("t_by_day") or 0) >= PASS_T and (beat or 0) >= PASS_RANDOM)
        out[name] = res
    out["_data"] = {"name_days": int(df[["date", "symbol"]].drop_duplicates().shape[0]),
                    "name_days_with_readings": int(df[df["vpin"].notna()][["date", "symbol"]].drop_duplicates().shape[0]),
                    "dates": [str(df["date"].min()), str(df["date"].max())], "bars": int(len(df))}
    return out


def load(folder: str) -> pd.DataFrame:
    df = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{folder}/*.parquet"))], ignore_index=True)
    df["date"] = df["date"].astype(str)
    return df[df["pick"].astype(str).str.contains("gap") & (df["date"] < HOLDOUT_FROM)].reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backfill", required=True, help="folder of pool backfill parquet files")
    ap.add_argument("--min-namedays", type=int, default=MIN_NAMEDAYS)
    a = ap.parse_args()
    df = load(a.backfill)
    n = int(df[["date", "symbol"]].drop_duplicates().shape[0])
    if n < a.min_namedays:
        print(f"vpin gate: {n} gap name-days before the holdout, needs {a.min_namedays}; not run")
        return
    res = run(df)
    res["_run_at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M+00:00")
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"vpin_gate_{dt.date.today()}.json"
    p.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    print(p)


if __name__ == "__main__":
    main()
