"""Impromptu granular-data session (James, 17 Dec 2026): pre-stated intraday rules on the data we hold.

Part A - the recorder's tick backfill (paper-log server/orderflow_pool/backfill/, gap picks only, before the
locked holdout): the five trade-only order-flow ideas queued in ledger/idea_backlog.jsonl (T001, T005, T006, T009,
T013), each traded as its pre-stated direction, one trade per stock at a time, net of the bar's quoted spread (half
each way) and Tiered fees on a $600 stake.

Part B - 1-minute bars for small-cap news stock-days (project files news-breakout/bars_1min, 160 sessions 29 Apr-15
Dec 2026; the news day-high breakout test already used them). Three new long-only rules, settings fixed here:
  B1 intraday momentum (Gao, Han, Li and Zhou 2018): prior close -> 10:00 up X%: buy 15:30, sell at the close.
  B2 opening flush reclaim: gap up 10%+, falls F% below the open by 10:00, then closes back above the session VWAP
     before 11:00: buy the next minute, hold 30/60 min or to the close.
  B3 morning low holds: down D% from the prior close at 11:00, no new low 11:00-13:00: buy 13:00, sell at the close.
Costs: spread from a fit to 2,000 real NBBO quotes (news-breakout/quotes_sample.jsonl), crossed in and out, plus
Tiered fees on $600. Design 29 Apr-31 Aug, holdout 1 Sep-15 Dec (as the breakout study).

Every version is written to reports/tape/granular_session_<date>.json and counted. Nothing here can pass on its
own: the backfill holds ~120 gap name-days from 2 months, and Part B is one regime of 7.5 months.

    python research/autolab/tape/granular_session.py --backfill /tmp/bf --bars /mnt/project-files/news-breakout
"""
from __future__ import annotations

import argparse
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "reports" / "tape"
STAKE = 600.0
SPREAD_COEF = (11.89092653, 0.07239949, -0.32155773, -0.19047288, -0.14069773)   # log bps ~ px, adv, cum $vol, minute


def fee(px, stake=STAKE):
    """Tiered commission + exchange fee, one side, as a fraction of the stake."""
    sh = max(1.0, np.floor(stake / px))
    val = sh * px
    return (min(max(0.35, 0.0035 * sh), 0.01 * val) + 0.0032 * sh) / val


def summarise(net, dates, extra=None):
    net = np.asarray(net, float)
    out = {"trades": int(len(net))}
    if len(net):
        d = pd.Series(net).groupby(np.asarray(dates)).mean()
        out.update(net_pct=round(100 * net.mean(), 3), win=round(float((net > 0).mean()), 3),
                   t_by_day=round(float(d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))), 2) if len(d) > 2 else None,
                   days=int(len(d)), days_pos=int((d > 0).sum()))
    if extra:
        out.update(extra)
    return out


# ---------------- Part A: tick backfill ----------------

def part_a(folder: str) -> dict:
    df = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{folder}/*.parquet"))], ignore_index=True)
    df = df[df["pick"].astype(str).str.contains("gap") & (df["date"] < "2025-12-01")]
    df = df.sort_values(["date", "symbol", "bar"]).reset_index(drop=True)
    g = df.groupby(["date", "symbol"])
    # rank within the name-day so far (no look-ahead): share of earlier bars at or below this one
    for c in ("speed", "block_share", "avg_size", "ofi_norm"):
        df[c + "_q"] = g[c].transform(lambda s: s.expanding().apply(lambda x: (x[:-1] <= x[-1]).mean() if len(x) > 5 else np.nan, raw=True))
    df["minute"] = g.cumcount()
    rules = {
        "T001_fast_tape_short_5": ("speed_q", ">=", 0.8, -1, 5, None),
        "T001_fast_tape_short_15": ("speed_q", ">=", 0.8, -1, 15, None),
        "T006_block_fade_short_15": ("block_share_q", ">=", 0.8, -1, 15, None),
        "T009_small_prints_long_15": ("avg_size_q", "<=", 0.2, 1, 15, None),
        "T013_gap_ofi_fade_short_5": ("ofi_norm_q", ">=", 0.8, -1, 5, None),
        "T013_gap_ofi_fade_long_5": ("ofi_norm_q", "<=", 0.2, 1, 5, None),
        "T005_open_hour_ofi_reversal_short_15": ("ofi_norm_q", ">=", 0.8, -1, 15, 30),
        "T005_open_hour_ofi_reversal_long_15": ("ofi_norm_q", "<=", 0.2, 1, 15, 30),
    }
    out = {}
    for name, (col, op, thr, side, hold, maxmin) in rules.items():
        sig = (df[col] >= thr) if op == ">=" else (df[col] <= thr)
        if maxmin is not None:
            sig &= df["minute"] < maxmin
        fwd = df[f"fwd_{hold}"]
        nets, gross, dates, last = [], [], [], {}
        for i in np.flatnonzero(sig.to_numpy() & fwd.notna().to_numpy() & df["spread_bps"].notna().to_numpy()):
            key = (df.at[i, "date"], df.at[i, "symbol"])
            if key in last and df.at[i, "minute"] < last[key]:
                continue                                    # one trade per stock at a time
            last[key] = df.at[i, "minute"] + hold
            gr = side * fwd.iat[i]
            cost = df.at[i, "spread_bps"] / 1e4 + 2 * fee(df.at[i, "mid"])
            nets.append(gr - cost); gross.append(gr); dates.append(df.at[i, "date"])
        out[name] = summarise(nets, dates, {"gross_pct": round(100 * float(np.mean(gross)), 3) if gross else None,
                                             "median_spread_bps": round(float(df.loc[sig, "spread_bps"].median()), 1)})
    out["_data"] = {"name_days": int(df[["date", "symbol"]].drop_duplicates().shape[0]),
                    "dates": [df["date"].min(), df["date"].max()], "bars": int(len(df))}
    return out


# ---------------- Part B: 1-minute news stock-days ----------------

def spread_bps(px, adv, cdv, k):
    b = SPREAD_COEF
    return float(np.exp(b[0] + b[1] * np.log(px) + b[2] * np.log(max(adv, 1)) + b[3] * np.log1p(cdv) + b[4] * np.log1p(k)))


def part_b(folder: str) -> dict:
    nd = pd.read_parquet(f"{folder}/news_stock_days.parquet")
    nd["d"] = pd.to_datetime(nd["day"]).dt.strftime("%Y-%m-%d")
    meta = nd.set_index(["d", "symbol"])[["adv", "pc"]]
    res = {k: [] for k in ("B1", "B2", "B3")}
    for f in sorted(glob.glob(f"{folder}/bars_1min/*.parquet")):
        day = Path(f).stem
        bars = pd.read_parquet(f)
        bars["t"] = pd.to_datetime(bars["t"], utc=True).dt.tz_convert("America/New_York")
        bars["k"] = (bars["t"].dt.hour * 60 + bars["t"].dt.minute) - 570
        bars = bars[(bars["k"] >= 0) & (bars["k"] < 390)]
        for sym, b in bars.groupby("symbol"):
            if (day, sym) not in meta.index:
                continue
            adv, pc = meta.loc[(day, sym)].to_numpy(float) if meta.loc[(day, sym)].ndim == 1 else meta.loc[(day, sym)].iloc[0].to_numpy(float)
            if not (pc > 0) or len(b) < 60:
                continue
            b = b.set_index("k").sort_index()
            full = b.reindex(range(390))
            c = full["c"].ffill()
            if pd.isna(c.iloc[0]) and pd.isna(full["o"].iloc[:5]).all():
                continue
            o = float(b["o"].iloc[0]) if b.index[0] <= 5 else np.nan
            dv = (full["c"] * full["v"]).fillna(0).cumsum()
            vw = dv / full["v"].fillna(0).cumsum().replace(0, np.nan)
            close = float(c.iloc[-1])
            day_cost = lambda px, k: spread_bps(px, adv, float(dv.iloc[k]), k) / 1e4 + 2 * fee(px)
            # B1: intraday momentum, prior close -> 10:00
            r30 = c.iloc[29] / pc - 1 if not pd.isna(c.iloc[29]) else np.nan
            if not pd.isna(r30) and not pd.isna(c.iloc[359]):
                for x in (0.03, 0.05, 0.10):
                    if r30 >= x:
                        for confirm in (False, True):
                            if confirm and c.iloc[359] < c.iloc[29]:
                                continue
                            px = float(c.iloc[359])
                            res["B1"].append((day, f"B1_mom_x{int(x*100)}_{'confirm' if confirm else 'any'}", close / px - 1 - day_cost(px, 360)))
            # B2: opening flush reclaim on gap-ups
            if o == o and o / pc - 1 >= 0.10:
                lows = full["l"].iloc[:30]
                for fl in (0.05, 0.10):
                    # causal: the flush is the first minute (before 10:00) whose low is F% under the open;
                    # entry is the bar after the first later close above VWAP (only bars already seen)
                    hit_fl = lows.index[(lows <= o * (1 - fl)).fillna(False).to_numpy()]
                    if len(hit_fl):
                        kl = int(hit_fl[0])
                        hits = [k for k in range(kl + 1, 90) if not pd.isna(full["c"].iloc[k]) and full["c"].iloc[k] > vw.iloc[k]]
                        if hits:
                            ke = hits[0] + 1
                            if ke >= 389 or pd.isna(full["o"].iloc[ke]) and pd.isna(c.iloc[ke]):
                                continue
                            px = float(full["o"].iloc[ke]) if not pd.isna(full["o"].iloc[ke]) else float(c.iloc[ke])
                            for hold in (30, 60, None):
                                kx = 389 if hold is None else min(ke + hold, 389)
                                res["B2"].append((day, f"B2_flush{int(fl*100)}_hold{hold or 'close'}", float(c.iloc[kx]) / px - 1 - day_cost(px, ke)))
            # B3: morning low holds
            if not pd.isna(c.iloc[90]) and not pd.isna(c.iloc[210]):
                low_am = full["l"].iloc[:91].min(); low_mid = full["l"].iloc[91:211].min()
                for dd in (0.10, 0.20):
                    if c.iloc[90] / pc - 1 <= -dd and (pd.isna(low_mid) or low_mid >= low_am):
                        px = float(c.iloc[210])
                        res["B3"].append((day, f"B3_lowhold_d{int(dd*100)}", close / px - 1 - day_cost(px, 211)))
    out = {}
    for fam, rows in res.items():
        df = pd.DataFrame(rows, columns=["day", "version", "net"])
        for v, g in df.groupby("version"):
            des, hold = g[g["day"] < "2026-09-01"], g[g["day"] >= "2026-09-01"]
            out[v] = {"design": summarise(des["net"], des["day"]), "holdout": summarise(hold["net"], hold["day"])}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backfill", default="/tmp/bf")
    ap.add_argument("--bars", default="/mnt/project-files/news-breakout")
    ap.add_argument("--date", default=pd.Timestamp.now().strftime("%Y-%m-%d"))
    a = ap.parse_args()
    res = {"part_a_backfill": part_a(a.backfill), "part_b_news_minutes": part_b(a.bars)}
    res["trials"] = len([k for k in res["part_a_backfill"] if not k.startswith("_")]) + len(res["part_b_news_minutes"])
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"granular_session_{a.date}.json"
    p.write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
