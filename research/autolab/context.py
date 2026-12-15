"""What the loop knows before it chooses what to test: market, paper trading, past research.

Written every run to reports/context.md + context.json and appended to
ledger/context_log.jsonl (one line a run), so later rounds can see which market
conditions each idea was born in. This steers WHAT gets tested. It never
changes HOW an idea is judged: the gates in controls.py stay the same.

Sources (all read-only):
  - market state from the daily panel (trend, volatility, breadth, how many
    of each event type the market is producing right now vs normal)
  - the paper bots' branch `paper-log` (trades, nightly reviewer, squeeze
    shorts, crawler news labels), refreshed every 15 minutes by the bots
  - the Obsidian vault (seed copy in project files until the vault repo exists)
    and earlier backtests in project files
"""
from __future__ import annotations

import csv
import io
import json
import subprocess
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from controls import HERE, LEDGER, _append
from families import BY_NAME, FAMILIES, clear_cache

REPO = HERE.parents[1]
VAULT_DIRS = [Path("/home/user/trading-bot-vault"), Path("/mnt/project-files/obsidian-vault-seed/")]
PAST = Path("/mnt/project-files/backtesting-data/")


def _git(path):
    try:
        return subprocess.run(["git", "-C", str(REPO), "show", f"origin/paper-log:{path}"],
                              capture_output=True, text=True, timeout=60, check=True).stdout
    except Exception:
        return None


def _ls(path):
    try:
        out = subprocess.run(["git", "-C", str(REPO), "ls-tree", "--name-only", f"origin/paper-log:{path}"],
                             capture_output=True, text=True, timeout=60, check=True).stdout
        return out.split()
    except Exception:
        return []


def market_state(mkt) -> dict:
    out = {"as_of": str(mkt.dates[-1].date())}
    cols = list(mkt.cols)
    if "SPY" in cols:
        spy = pd.Series(mkt.c[:, cols.index("SPY")], index=mkt.dates).dropna()
        r = spy.pct_change()
        out.update({"spy_vs_200d_pct": round(100 * (spy.iloc[-1] / spy.rolling(200).mean().iloc[-1] - 1), 1),
                    "spy_20d_pct": round(100 * (spy.iloc[-1] / spy.iloc[-21] - 1), 1),
                    "spy_vol_20d_annual_pct": round(100 * r.iloc[-20:].std() * 252 ** 0.5, 1),
                    "spy_vol_percentile_5y": round(100 * float((r.rolling(20).std().iloc[-1260:] <= r.iloc[-20:].std()).mean()))})
        out["regime"] = (("up" if out["spy_vs_200d_pct"] > 0 else "down") + "trend, "
                         + ("stressed" if out["spy_vol_percentile_5y"] >= 80 else
                            "calm" if out["spy_vol_percentile_5y"] <= 30 else "normal") + " volatility")
    ma50 = mkt.df["close"].rolling(50, min_periods=30).mean().to_numpy()
    last = mkt.main[-1]
    out["breadth_pct_above_50d"] = round(100 * float((mkt.c[-1][last] > ma50[-1][last]).mean()))
    # what the market is offering: each idea's signals in the last 5 sessions vs its usual 5-session count
    offer = {}
    for fam in FAMILIES:
        for tier in ("main", "small"):
            p = fam.variants()[0]
            try:
                per_day = fam.sig(mkt, tier, p).sum(axis=1)
            except Exception:
                continue
            usual = float(per_day[-252:].mean() * 5)
            offer[f"{fam.name}@{tier}"] = {"last_5_days": int(per_day[-5:].sum()), "usual_5_days": round(usual, 1)}
        clear_cache()   # ~300 families' memoised arrays at once ran out of memory (14 Dec)
    out["signals_on_offer"] = offer
    return out


def paper_state() -> dict:
    subprocess.run(["git", "-C", str(REPO), "fetch", "-q", "origin", "paper-log"], capture_output=True, timeout=120)
    out = {}
    for name, path in (("reclaim", "trades.csv"), ("squeeze", "squeeze/trades.csv")):
        txt = _git(path)
        rows = list(csv.DictReader(io.StringIO(txt))) if txt else []
        closed = [r for r in rows if r.get("net_usd") not in (None, "")]
        out[name] = {"trades": len(rows), "closed": len(closed),
                     "net_usd": round(sum(float(r["net_usd"]) for r in closed), 2)}
    latest = _git("analysis/latest.json")
    if latest:
        d = json.loads(latest)
        out["reviewer"] = {"date": d.get("date"), "go_live": (d.get("go_live") or {}).get("status"),
                           "avg_weekly_net_pct": (d.get("go_live") or {}).get("avg_weekly_net_pct"),
                           "headlines": d.get("headlines", [])[:6], "proposals": len(d.get("proposals") or [])}
    days = sorted(_ls("crawler/days"))
    labels, big = Counter(), Counter()
    for day in days[-3:]:
        for line in (_git(f"crawler/days/{day}/signals.jsonl") or "").splitlines():
            try:
                s = json.loads(line)
            except ValueError:
                continue
            labels[s.get("label") or s.get("type")] += 1
            if s.get("large_cap"):
                big[s.get("label") or s.get("type")] += 1
    out["news_last_3_days"] = {"days": days[-3:], "by_label": dict(labels.most_common(12)),
                               "large_cap_by_label": dict(big.most_common(8))}
    return out


def knowledge() -> dict:
    vault = next((d for d in VAULT_DIRS if d.exists()), None)
    notes = sorted(str(p.relative_to(vault)) for p in vault.rglob("*.md")) if vault else []
    try:
        past = sorted(p.name for p in PAST.iterdir() if p.is_dir())
    except OSError:
        past = []
    return {"vault": str(vault) if vault else None, "vault_notes": notes, "past_backtests": past}


def write_context(mkt, today: str) -> dict:
    ctx = {"date": today, "market": market_state(mkt), "paper": paper_state(), "knowledge": knowledge()}
    out = HERE / "reports"
    out.mkdir(exist_ok=True)
    (out / "context.json").write_text(json.dumps(ctx, indent=1, default=str))
    m, p, k = ctx["market"], ctx["paper"], ctx["knowledge"]
    L = [f"# What the loop knows, {today}", "", "## Market (daily bars to " + m["as_of"] + ")",
         f"- Regime: {m.get('regime', 'n/a')}. S&P 500 fund {m.get('spy_vs_200d_pct')}% vs its 200-day average, "
         f"{m.get('spy_20d_pct')}% over 20 days, volatility {m.get('spy_vol_20d_annual_pct')}% a year "
         f"(higher than {m.get('spy_vol_percentile_5y')}% of the last 5 years).",
         f"- {m['breadth_pct_above_50d']}% of liquid stocks are above their 50-day average.", "",
         "Signals the market is producing now (last 5 sessions vs a usual 5 sessions):", "",
         "| Idea | Last 5 days | Usual |", "|---|---|---|"]
    L += [f"| {k2} | {v['last_5_days']} | {v['usual_5_days']} |" for k2, v in m["signals_on_offer"].items()]
    L += ["", "## Paper trading (branch paper-log)"]
    for s in ("reclaim", "squeeze"):
        L.append(f"- {s}: {p[s]['trades']} trades, {p[s]['closed']} closed, net ${p[s]['net_usd']}")
    if p.get("reviewer"):
        r = p["reviewer"]
        L.append(f"- Nightly reviewer ({r['date']}): go-live gate {r['go_live']}; {r['proposals']} proposals.")
        L += [f"  - {h}" for h in r["headlines"]]
    n = p["news_last_3_days"]
    L += [f"- Crawler news, {', '.join(n['days']) or 'no days yet'}: " + ", ".join(f"{a} {b}" for a, b in n["by_label"].items())]
    L += ["", "## Past research to read before choosing ideas",
          f"- Vault: {k['vault'] or 'not found'} ({len(k['vault_notes'])} notes)",
          "- Earlier backtests (project files backtesting-data/): " + "; ".join(k["past_backtests"]),
          "- `FAILED_ALREADY.md`, `reports/scoreboard.md`, `reports/forward.md`, `ledger/idea_backlog.jsonl`"]
    (out / "context.md").write_text("\n".join(L) + "\n")
    _append("context_log.jsonl", {"date": today, **{k2: v for k2, v in m.items() if k2 != "signals_on_offer"},
                                  "paper_trades": p["reclaim"]["trades"] + p["squeeze"]["trades"]})
    return ctx
