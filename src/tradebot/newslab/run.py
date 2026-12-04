"""Nightly: bring the news learning dataset up to date and summarise it (docs/news-lab.md).

Reads the crawler signals stored in <state>/crawler/, fetches the prices each one needs from Alpaca, and
writes <state>/analysis/news_events.csv (the dataset), news_lab.json and news_lab.md (the summary).
Rows whose 5-day outcome is not in yet are recomputed each night until it is. Report-only: nothing here
feeds a trading rule.

Usage: python -m tradebot.newslab.run --state paper-log
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import yaml

from tradebot.analyst import shadow
from tradebot.newslab import dataset as D

NY = "America/New_York"
ROOT = Path(__file__).resolve().parents[3]
SETTLE_DAYS = 12          # calendar days after which a row is final even if a price is missing


def update(state: Path, alp, cfg_an: dict, cfg_paper: dict, now: pd.Timestamp | None = None, log=print) -> pd.DataFrame:
    now = now or pd.Timestamp.now(tz="UTC")
    sig = D.read_signals(state)
    f = state / "analysis" / "news_events.csv"
    old = pd.read_csv(f) if f.exists() and f.stat().st_size > 5 else pd.DataFrame()
    if sig.empty:
        return old
    final = set()
    if len(old):
        seen = pd.to_datetime(old["seen_at"], utc=True, format="ISO8601")
        final = set(old.loc[old["r_d5"].notna() | (seen < now - pd.Timedelta(days=SETTLE_DAYS)), "id"])
    todo = sig[~sig["id"].isin(final)]
    if todo.empty:
        return old
    start = todo["seen_at"].min().tz_convert(NY).normalize()
    cal = alp.calendar((start - pd.Timedelta(days=1)).date().isoformat(), (now.tz_convert(NY) + pd.Timedelta(days=1)).date().isoformat())
    ses = D.sessions(cal)
    ses = ses[ses["open"] <= now - pd.Timedelta(minutes=16)].reset_index(drop=True)       # sessions that have started (the free feed lags 15 min)
    syms = sorted(set(todo["symbol"]) | {"SPY"})
    syms = [s for s in syms if s.isalpha() and len(s) <= 5]
    end = now - pd.Timedelta(minutes=16)
    log(f"news lab: {len(todo)} signals to measure on {len(syms)} symbols from {start.date()}")
    b15 = alp.bars(syms, "15Min", start.tz_convert("UTC"), end, feed="sip")
    daily = alp.bars(syms, "1Day", (start - pd.Timedelta(days=45)).tz_convert("UTC"), end, feed="sip")
    # regular hours only: the entry and the close are session prices
    if len(b15):
        keep = pd.Series(False, index=b15.index)
        for s in ses.itertuples():
            keep |= (b15["t"] >= s.open) & (b15["t"] < s.close)
        b15 = b15[keep]
    new = D.outcomes(todo, b15, daily, ses, lambda px: shadow.cost_pct(px, cfg_an, cfg_paper))
    new["tradable"] = D.tradable(new)
    allrows = pd.concat([old[old["id"].isin(final)] if len(old) else old, new], ignore_index=True)
    allrows["seen_at"] = pd.to_datetime(allrows["seen_at"], utc=True, format="ISO8601")
    allrows = allrows.sort_values(["seen_at", "id"]).reset_index(drop=True)
    f.parent.mkdir(parents=True, exist_ok=True)
    allrows.to_csv(f, index=False)
    return allrows


def summarise(d: pd.DataFrame, cfg: dict) -> dict:
    lab = cfg.get("news_lab", {})
    min_n = lab.get("min_events_to_judge", 30)
    if d.empty:
        return dict(signals=0, measured=0, days=0, min_events=min_n, all=[], tradable=[], mood=[])
    m = d[d["entry_price"].notna()]
    t = m[m["tradable"].astype(str) == "True"]
    mood = []
    if len(m):
        x = m.assign(up=pd.to_numeric(m["spy_5d_pct"], errors="coerce") > 0, x=pd.to_numeric(m["x_d1"], errors="coerce")).dropna(subset=["x"])
        for name, g in (("market up over 5 days", x[x["up"]]), ("market down over 5 days", x[~x["up"]])):
            mood.append(dict(mood=name, events=int(len(g)), avg_x_d1_pct=round(float(g["x"].mean()) * 100, 3) if len(g) else None))
    return dict(signals=int(len(d)), measured=int(len(m)), days=int(m["entry_date"].nunique()), first_day=str(m["entry_date"].min()) if len(m) else None,
                weak_left_out=int(d["weak"].notna().sum()), tradable_events=int(len(t)), min_events=min_n,
                all=D.by_label(m, min_n), tradable=D.by_label(t, min_n), mood=mood)


def report_lines(s: dict) -> list[str]:
    n = lambda x, nd=2: "n/a" if x is None else f"{x:+.{nd}f}"  # noqa: E731
    out = ["## News lab: what prices did after each kind of news", ""]
    if not s.get("measured"):
        return out + ["No crawler signals measured yet.", ""]
    out += [f"{s['measured']} of {s['signals']} stored signals measured over {s['days']} day(s) from {s['first_day']}; {s['tradable_events']} were on stocks the bot may trade "
            f"($1bn+, $5+, $10m a day). Bought at the first 15-minute bar after the crawler saw the news, results against SPY, before costs. "
            f"**A news type needs {s['min_events']} events before it means anything; until then this is a count, not evidence.**", ""]
    for title, rows in (("Stocks the bot may trade", s["tradable"]), ("Every stock the crawler covers", s["all"])):
        if not rows:
            continue
        out += [f"**{title}**", "", "| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |", "|---|---|---|---|---|---|---|---|"]
        out += [f"| {r['label']} | {r['events']} | {n(r['x_close']['avg_pct'])}% | {n(r['x_d1']['avg_pct'])}% ({r['x_d1']['n']}) | {n(r['x_d5']['avg_pct'])}% ({r['x_d5']['n']}) | "
                f"{'n/a' if r['x_d1']['win_pct'] is None else format(r['x_d1']['win_pct'], '.0f') + '%'} | {r['avg_cost_pct']:.2f}% | {'yes' if r['enough'] else 'no'} |" for r in rows[:15]]
        out.append("")
    if s.get("mood"):
        out.append("By market mood (next day, against SPY): " + "; ".join(f"{m['mood']} {n(m['avg_x_d1_pct'])}% over {m['events']} events" for m in s["mood"]) + ".")
        out.append("")
    return out


def main() -> int:
    from tradebot.paper.alpaca import Alpaca
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default=str(ROOT / "data" / "paper"))
    a = ap.parse_args()
    state = Path(a.state)
    cfg = yaml.safe_load(open(ROOT / "config" / "analyst.yaml"))
    d = update(state, Alpaca(), cfg, yaml.safe_load(open(ROOT / "config" / "paper.yaml")))
    s = summarise(d, cfg)
    (state / "analysis").mkdir(parents=True, exist_ok=True)
    (state / "analysis" / "news_lab.json").write_text(json.dumps(s, indent=1, default=str))
    text = "\n".join(report_lines(s)) + "\n"
    (state / "analysis" / "news_lab.md").write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
