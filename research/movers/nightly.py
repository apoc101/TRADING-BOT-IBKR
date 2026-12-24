"""Nightly "unexplained movers" round: label today's big movers, score old ones, learn.

Run after the US close (the scheduled Claude session in thread "Explain moves with
no news catalyst" runs it; see ROUTINE.md). Steps:
  1. Load the shared daily panel (autolab) and append any missing recent days from
     Alpaca for every symbol (adjusted + raw).
  2. Find the new big movers (events.build: +15% close-to-close on 2x+ relative
     volume) with their technical features.
  3. Attach catalysts: the crawler feed stored on branch paper-log (crawler/days),
     Alpaca news (from 29 Apr 2026), SEC 8-Ks from branch research-data where they
     reach. Look back two sessions, so a stale release (the EVRL case) is found.
  4. Label the driver (study.label) and append to the ledger (ledger/movers.jsonl).
  5. Fill in forward results for every ledger row whose holding window has ended
     (next-open entry, IBKR Tiered + spread by tier; long and short; 1/3/5/10 days).
  6. Write reports/latest.json + latest.md (forward scoreboard by driver vs the
     backtest, crawler gaps, ideas for the research loop) and mirror them to
     project files movers-research/.
It never trades and never changes a live config.
Usage: python -I research/movers/nightly.py [--date YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from autolab import data as ad  # noqa: E402
from autolab import engine as en  # noqa: E402
import events as evm  # noqa: E402
import news as nwm  # noqa: E402
import study as stm  # noqa: E402
import setups as sem  # noqa: E402

REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "src"))
from tradebot.data import datarepo  # noqa: E402  (results folders may live in the data repo: TRADEBOT_DATA_DIR)

LEDGER = datarepo.local("research/movers/ledger") / "movers.jsonl"
REPORTS = datarepo.local("research/movers/reports")
SHARED = Path(os.environ.get("MOVERS_SHARED", "/mnt/project-files/movers-research/"))
OUT = evm.OUT
HOLDS = (1, 3, 5, 10)
SKIP_TYPES = {"momentum-mover", "trading-halt", "trading-resume"}


# ---------- 1. panel ----------
def _bars(symbols, start, end, adjustment):
    h = {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}
    got = {}
    for i in range(0, len(symbols), 100):
        tok = None
        while True:
            q = {"symbols": ",".join(symbols[i:i + 100]), "timeframe": "1Day", "start": start, "end": end,
                 "adjustment": adjustment, "feed": "sip", "limit": 10000}
            if tok:
                q["page_token"] = tok
            for _ in range(6):
                r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=q, headers=h, timeout=60)
                if r.status_code != 429:
                    break
                import time; time.sleep(5)
            r.raise_for_status()
            d = r.json()
            for s, bs in (d.get("bars") or {}).items():
                for b in bs:
                    got.setdefault(s, {})[b["t"][:10]] = (b["o"], b["h"], b["l"], b["c"], b["v"])
            tok = d.get("next_page_token")
            if not tok:
                break
    return got


def panel_upto(day: pd.Timestamp) -> dict:
    p = ad.load_shared(max_age_days=10)
    if p is None:
        raise SystemExit("no shared panel younger than 10 days: the research loop refreshes it")
    last = p["close"].index[-1]
    if last >= day:
        end = (pd.Timestamp.now("UTC") - pd.Timedelta(minutes=16)).strftime("%Y-%m-%dT%H:%M:%SZ")
        return add_new_listings({k: v.loc[:day] for k, v in p.items()}, end)
    syms = list(p["close"].columns)
    start = (last + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    # the free plan refuses SIP data from the last 15 minutes, so never ask past now - 16 min
    end_ts = min(pd.Timestamp(day + pd.Timedelta(days=1), tz="UTC"), pd.Timestamp.now("UTC") - pd.Timedelta(minutes=16))
    end = end_ts.strftime("%Y-%m-%dT%H:%M:%SZ")
    adj, raw = _bars(syms, start, end, "all"), _bars(syms, start, end, "raw")
    new_days = sorted({d for v in adj.values() for d in v})
    if not new_days:
        return p
    idx = pd.to_datetime(new_days)
    add = {k: pd.DataFrame(np.nan, index=idx, columns=syms, dtype="float32") for k in ad.FIELDS}
    for s, v in adj.items():
        if s not in add["close"].columns:
            continue
        for d, (o, hh, ll, c, vol) in v.items():
            for k, x in zip(("open", "high", "low", "close", "volume"), (o, hh, ll, c, vol)):
                add[k].at[pd.Timestamp(d), s] = x
    for s, v in raw.items():
        if s in add["rclose"].columns:
            for d, b in v.items():
                add["rclose"].at[pd.Timestamp(d), s] = b[3]
    print("appended days:", new_days, flush=True)
    p = {k: pd.concat([p[k], add[k]]) for k in ad.FIELDS}
    return add_new_listings(p, end)


def add_new_listings(p: dict, end: str) -> dict:
    """Tickers Alpaca lists now but the shared panel lacks (new listings, SPAC renames such as EVRL)."""
    have = set(p["close"].columns)
    funds = ad.funds()
    new = sorted(s for s in ad.symbols() if s not in have and s not in funds)
    if not new:
        return p
    start = (p["close"].index[-1] - pd.Timedelta(days=420)).strftime("%Y-%m-%d")
    adj, raw = _bars(new, start, end, "all"), _bars(new, start, end, "raw")
    new = [s for s in new if s in adj]
    idx = p["close"].index
    add = {k: pd.DataFrame(np.nan, index=idx, columns=new, dtype="float32") for k in ad.FIELDS}
    for s in new:
        for d, (o, hh, ll, c, vol) in adj[s].items():
            t = pd.Timestamp(d)
            if t in idx:
                for k, x in zip(("open", "high", "low", "close", "volume"), (o, hh, ll, c, vol)):
                    add[k].at[t, s] = x
        for d, b in raw.get(s, {}).items():
            if pd.Timestamp(d) in idx:
                add["rclose"].at[pd.Timestamp(d), s] = b[3]
    print("added new listings:", len(new), flush=True)
    return {k: pd.concat([p[k], add[k]], axis=1) for k in ad.FIELDS}


# ---------- 3. catalysts ----------
def crawler_signals(days: list[pd.Timestamp]) -> pd.DataFrame:
    # paper-log lives in the bot repo or the data repo (config/data_repo.txt)
    ref = datarepo.fetch("paper-log") or "FETCH_HEAD"
    rows = []
    for d in days:
        r = subprocess.run(["git", "-C", str(REPO), "show", f"{ref}:crawler/days/{d.date()}/signals.jsonl"],
                           capture_output=True, text=True)
        for line in r.stdout.splitlines():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return pd.DataFrame(rows)


def attach_catalysts(ev: pd.DataFrame, cal: pd.DatetimeIndex) -> pd.DataFrame:
    days = sorted(set(ev.date))
    look = sorted({cal[cal.get_loc(d) - k] for d in days for k in (0, 1, 2)})
    cs = crawler_signals(look)
    out = []
    for r in ev.itertuples():
        i = cal.get_loc(r.date)
        a, b, c = (nwm.close_utc(x) for x in (cal[i - 2], cal[i - 1], r.date))
        c_end = c + pd.Timedelta(hours=4)        # after-hours of the event day counts as reaction
        row = dict(crawler_same=0, crawler_lag=0, crawler_said_none=False, crawler_shares=np.nan,
                   crawler_titles="")
        if len(cs):
            mine = cs[cs.ticker == r.sym]
            if len(mine):
                t = pd.to_datetime(mine.event_time.fillna(mine.first_seen_at), utc=True, errors="coerce")
                cat = ~mine.type.isin(SKIP_TYPES) & (mine.get("data").map(
                    lambda d: not (isinstance(d, dict) and d.get("roundup"))) if "data" in mine else True)
                row["crawler_same"] = int((cat & (t >= b) & (t < c)).sum())
                row["crawler_lag"] = int((cat & (t >= a) & (t < b)).sum())
                movers = mine[mine.type == "momentum-mover"]
                row["crawler_said_none"] = bool(len(movers)) and bool(
                    movers.title.str.contains("no catalyst", case=False).any())
                sh = pd.to_numeric(mine.shares_outstanding, errors="coerce").dropna()
                row["crawler_shares"] = float(sh.iloc[-1]) if len(sh) else np.nan
                row["crawler_titles"] = " | ".join(mine[cat & (t >= a) & (t < c_end)].title.astype(str).head(4))
        out.append(row)
    ev = pd.concat([ev.reset_index(drop=True), pd.DataFrame(out)], axis=1)
    # Alpaca news and SEC 8-Ks, same windows as the backtest
    news_rows = []
    for day, g in ev.groupby("date"):
        i = cal.get_loc(day)
        items = nwm.fetch_day(day, cal[i - 2], sorted(g.sym.unique())) if cal[i - 2] >= nwm.NEWS_START else []
        cut = nwm.close_utc(cal[i - 1])
        for r in g.itertuples():
            same = lag = recap = 0
            heads = []
            for n in items:
                if r.sym not in (n["symbols"] or []):
                    continue
                ts = pd.Timestamp(n["created_at"])
                if nwm.RECAP.search(n["headline"] or "") or len(n["symbols"] or []) > 5:
                    recap += 1; continue
                same += ts >= cut; lag += ts < cut
                heads.append(n["headline"])
            news_rows.append(dict(idx=r.Index, news_same=same, news_lag=lag, recap=recap,
                                  news_titles=" | ".join(heads[:3])))
    nr = pd.DataFrame(news_rows).set_index("idx")
    ev = ev.join(nr)
    k8f = OUT / "sec" / "sec_8k.csv.gz"
    ev["k8_same"], ev["k8_lag"], ev["k8_known"] = 0, 0, False
    if k8f.exists():
        k8 = pd.read_csv(k8f, usecols=["ticker", "accepted"])
        k8["ts"] = pd.to_datetime(k8.accepted).dt.tz_localize("America/New_York", ambiguous="NaT",
                                                              nonexistent="NaT").dt.tz_convert("UTC")
        reach = k8.ts.max()
        g8 = {s: d.ts.dropna().values for s, d in k8.groupby("ticker")}
        for r in ev.itertuples():
            i = cal.get_loc(r.date)
            a, b, c = (nwm.close_utc(x) for x in (cal[i - 2], cal[i - 1], r.date))
            if c > reach:
                continue
            ts = g8.get(r.sym, np.array([], dtype="datetime64[ns]"))
            a, b, c = (x.to_datetime64() for x in (a, b, c))
            ev.at[r.Index, "k8_same"] = int(((ts >= b) & (ts < c)).sum())
            ev.at[r.Index, "k8_lag"] = int(((ts >= a) & (ts < b)).sum())
            ev.at[r.Index, "k8_known"] = True
    # the crawler is the main source from 2 Dec 2026: fold it into the same flags
    ev["news_same"] = ev.news_same.fillna(0) + ev.crawler_same
    ev["news_lag"] = ev.news_lag.fillna(0) + ev.crawler_lag
    return ev


# ---------- 4b. the chart the day before (setups.py, 5 Dec 2026) ----------
SETUP_KEYS = ("dist_52w_high", "big_range_days_20", "movers_60d", "base20", "rvol1", "log_price",
              "range_ratio_5_60", "vol_dry_5_60", "nr7", "inside_day")


def add_setup(new: pd.DataFrame, p: dict) -> pd.DataFrame:
    """Setup features at the close BEFORE the move (prefixed pre_), plus the 'in play' flag that setups.py
    found raises the odds of a no-catalyst breakout most: 50%+ below the 52-week high, 2+ days with a 10%+
    range in the last 20, and a +15% day in the last 60."""
    syms = sorted(set(new.sym))
    sub = {k: v[syms] for k, v in p.items()}
    F = sem.features(sub)
    cal = p["close"].index
    for k in SETUP_KEYS:
        new[f"pre_{k}"] = [float(F[k][r.sym].iloc[cal.get_loc(pd.Timestamp(r.date)) - 1]) for r in new.itertuples()]
    new["pre_in_play"] = (new.pre_dist_52w_high <= -0.48) & (new.pre_big_range_days_20 >= 2) & (new.pre_movers_60d >= 1)
    return new


# ---------- 5. forward results ----------
def forward(led: pd.DataFrame, p: dict) -> pd.DataFrame:
    mkt = en.Market(p, ad.funds())
    cols = {c: j for j, c in enumerate(mkt.cols)}
    for side, tag in ((1, "long"), (-1, "short")):
        for h in HOLDS:
            col = f"{tag}_{h}d"
            if col not in led:
                led[col] = np.nan
            todo = led[led[col].isna()]
            ti, ni, idx, tiers = [], [], [], []
            for r in todo.itertuples():
                d = pd.Timestamp(r.date)
                if d not in mkt.dates or r.sym not in cols:
                    continue
                t = mkt.dates.get_loc(d)
                if t + h >= mkt.T:      # window not finished yet
                    continue
                ti.append(t); ni.append(cols[r.sym]); idx.append(r.Index); tiers.append(r.tier)
            if not idx:
                continue
            ti, ni, idx, tiers = map(np.array, (ti, ni, idx, tiers))
            for tr in np.unique(tiers):
                m = tiers == tr
                rule = en.Rule(side=side, hold=h, slip=stm.SLIP[tr], borrow=stm.BORROW[tr])
                t = en.simulate(mkt, ti[m], ni[m], rule)
                key = dict(zip(zip(t.ti, t.ni), t.net))
                for q, a, b in zip(idx[m], ti[m], ni[m]):
                    led.at[q, col] = key.get((a, b), np.nan)
    return led


# ---------- 6. reports ----------
def scoreboard(led: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (tier, drv), g in led.groupby(["tier", "driver"]):
        r = {"tier": tier, "driver": drv, "events": len(g)}
        for c in ("long_1d", "long_5d", "short_1d", "short_5d"):
            s = g[c].dropna()
            r[f"{c}_n"], r[f"{c}_mean"] = len(s), (s.mean() if len(s) else np.nan)
        rows.append(r)
    sb = pd.DataFrame(rows)
    bt = SHARED / "backtest_drivers_test.csv"
    if not bt.exists():
        bt = REPORTS / "backtest_drivers_test.csv"
    if bt.exists():
        b = pd.read_csv(bt)
        sb = sb.merge(b, on=["tier", "driver"], how="left")
    return sb


def write_reports(led: pd.DataFrame, new: pd.DataFrame, day: pd.Timestamp):
    REPORTS.mkdir(parents=True, exist_ok=True)
    sb = scoreboard(led)
    gaps = new[(new.crawler_said_none | (new.crawler_same + new.crawler_lag == 0))
               & ((new.news_same + new.news_lag - new.crawler_same - new.crawler_lag > 0)
                  | (new.k8_same + new.k8_lag > 0))]
    unexplained = new[new.catalyst == "none"].sort_values("ret", ascending=False)
    ideas = []
    for r in sb.itertuples():
        for c in ("long_5d", "short_5d"):
            n, m = getattr(r, f"{c}_n"), getattr(r, f"{c}_mean")
            if n >= 30 and m > 0.005:
                ideas.append({"driver": r.driver, "tier": r.tier, "trade": c, "forward_n": int(n),
                              "forward_mean_net": round(float(m), 4)})
    js = {"made": pd.Timestamp.now("UTC").isoformat(), "session": str(day.date()),
          "new_movers": int(len(new)), "unexplained": int(len(unexplained)),
          "by_driver_today": new.driver.value_counts().to_dict(),
          "crawler_gaps": gaps[["sym", "ret", "news_titles", "k8_same", "k8_lag"]].to_dict("records"),
          "top_unexplained": unexplained.head(15)[["sym", "tier", "ret", "rvol", "driver", "shares", "raw_close",
                                                  "peer_ret", "gap", "clv"]].round(4).to_dict("records"),
          "ideas_for_autolab": ideas,
          "scoreboard": sb.round(4).replace({np.nan: None}).to_dict("records"),
          "ledger_rows": int(len(led))}
    (REPORTS / "latest.json").write_text(json.dumps(js, indent=1, default=str))
    md = [f"# Movers round {day.date()}", "",
          f"{len(new)} new big movers (+15% on 2x volume), {len(unexplained)} with no catalyst found in the crawler, "
          f"Alpaca news or SEC 8-Ks (two-session look-back). Ledger: {len(led)} rows.", "",
          "## Today's drivers", "", new.driver.value_counts().to_string(), "",
          "## Top unexplained (technical label only)", "",
          unexplained.head(15)[["sym", "tier", "ret", "rvol", "driver", "shares", "peer_ret"]].round(3).to_markdown(index=False)
          if len(unexplained) else "none", "",
          "## Crawler gaps (catalyst elsewhere, crawler had none)", "",
          gaps[["sym", "ret", "news_titles"]].to_markdown(index=False) if len(gaps) else "none", "",
          "## Forward scoreboard (net per trade, next-open entry)", "",
          sb.round(4).to_markdown(index=False), "",
          "## Ideas for the research loop (forward n>=30, mean > +0.5%)", "",
          json.dumps(ideas, indent=1) if ideas else "none yet"]
    (REPORTS / "latest.md").write_text("\n".join(md))
    try:
        SHARED.mkdir(parents=True, exist_ok=True)
        for f in ("latest.json", "latest.md"):
            (SHARED / f).write_bytes((REPORTS / f).read_bytes())
        (SHARED / "movers_ledger.jsonl").write_bytes(LEDGER.read_bytes())
    except OSError as e:
        print("project-files mirror skipped:", e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None, help="session to label (default: last complete session)")
    a = ap.parse_args()
    now = pd.Timestamp.now("America/New_York")
    day = pd.Timestamp(a.date) if a.date else (now.normalize() if now.hour >= 17 else now.normalize() - pd.Timedelta(days=1))
    day = day.tz_localize(None) if day.tzinfo else day
    p = panel_upto(day)
    cal = p["close"].index
    day = cal[cal <= day][-1]
    led = pd.read_json(LEDGER, lines=True, dtype=False) if LEDGER.exists() and LEDGER.stat().st_size else pd.DataFrame()
    done = set(pd.to_datetime(led.date).dt.date) if len(led) else set()
    first = cal.get_loc(day) if day.date() not in done else len(cal)
    new = pd.DataFrame()
    if first < len(cal):
        new = evm.build(p, ad.funds(), first_ti=first)
        if len(new):
            new = attach_catalysts(new, cal)
            new = stm.add_shares(new.assign(date=new.date.astype("datetime64[ns]")))
            new["shares"] = new.shares.fillna(new.crawler_shares)
            new = stm.label(new)
            new = add_setup(new, p)
            new["tier"] = stm.tier(new)
            keep = [c for c in new.columns if not c.startswith("f_") and c not in ("ti", "ni", "date_sh", "turnover")]
            new = new[keep]
            new["date"] = new.date.dt.strftime("%Y-%m-%d")
            led = pd.concat([led, new], ignore_index=True)
    if len(led):
        led = forward(led, p)
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        led.to_json(LEDGER, orient="records", lines=True, date_format="iso", default_handler=str)
        write_reports(led, new if len(new) else led.iloc[0:0], day)
    print(f"session {day.date()}: {len(new)} new movers, ledger {len(led)} rows")


if __name__ == "__main__":
    main()
