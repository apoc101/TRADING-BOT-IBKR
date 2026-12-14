"""Build the dashboard's data file from the paper trader's log, and optionally publish it.

The paper trader writes its log to the `paper-log` branch (see docs/paper-trading.md). This module reads
that folder and writes one JSON file with everything the phone dashboard shows: run health, sleeve
balances, safety limits, open positions, closed trades against the random benchmark, today's scores,
signals and rejection reasons. No secrets go into it.

Publishing writes the JSON straight into a Cloudflare Workers KV namespace through Cloudflare's API.
The dashboard Worker (dashboard/worker) only reads it, behind a password, so the browser never sees
any Alpaca or GitHub key.

Usage:
  python -m tradebot.dashboard.build --state paper-log --out paper-log/dashboard/data.json [--publish]

Optional environment:
  GITHUB_TOKEN, GITHUB_REPOSITORY      recent workflow runs (status, links)
  APCA_API_KEY_ID, APCA_API_SECRET_KEY latest prices for open positions, market clock
  CLOUDFLARE_API_TOKEN, CLOUDFLARE_ACCOUNT_ID   needed for --publish
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
import requests
import yaml

from tradebot.config import load_rulebook

NY = "America/New_York"
ROOT = Path(__file__).resolve().parents[3]
KV_NAMESPACE = "bot-dashboard"           # must match dashboard/worker/wrangler.toml
KV_KEY = "latest"
PROBLEM_KINDS = ("reject", "unresolved", "unfilled", "error", "sell_fallback_market")


# --- reading the log ----------------------------------------------------------------
def read_events(day_dir: Path) -> list[dict]:
    f = day_dir / "events.jsonl"
    if not f.exists():
        return []
    out = []
    for line in f.read_text().splitlines():
        if line.strip():
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            e["at"] = ny_iso(day_dir.name, e.get("time"))
            out.append(e)
    return out


def ny_iso(day: str, hms: str | None) -> str | None:
    if not hms:
        return None
    try:
        return pd.Timestamp(f"{day} {hms}").tz_localize(NY).isoformat()
    except (ValueError, TypeError):
        return None


def num(x, nd=2):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return None if pd.isna(v) else round(v, nd)


def clean(x):
    """JSON-safe: NaN to None, numpy scalars to Python."""
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    if hasattr(x, "item"):
        x = x.item()
    if isinstance(x, float) and pd.isna(x):
        return None
    return x


# --- sleeves and safety -------------------------------------------------------------
def sleeve_block(name: str, scfg: dict, trades: pd.DataFrame, positions: list[dict], today: str,
                 cfg: dict, rules: dict) -> dict:
    """Balance and safety limits for one sleeve, worked out the same way as tradebot.paper.run."""
    start = float(scfg["start_balance_usd"])
    t = trades[trades["sleeve"] == name].copy()
    t["net_usd"] = t["net_usd"].astype(float)
    before = t.loc[t["date"] != today, "net_usd"].sum()
    realised_today = t.loc[t["date"] == today, "net_usd"].sum()
    opens = [p for p in positions if p["sleeve"] == name]
    open_risk = sum(max(0.0, (p["entry"] - p["stop_price"]) * p["qty"]) for p in opens)
    day_start = start + before
    balance = day_start + realised_today
    halt_limit = day_start * cfg["risk"]["daily_loss_halt_pct"] / 100
    halt_used = max(0.0, -realised_today) + open_risk

    # drawdown from the highest balance after any closed trade (rulebook: pause at 10%, stop at 15%)
    curve = start + t["net_usd"].cumsum()
    peak = max([start] + curve.tolist())
    dd = (peak - balance) / peak * 100 if peak else 0.0
    worst = float(((curve.cummax().clip(lower=start) - curve) / curve.cummax().clip(lower=start)).max() * 100) if len(curve) else 0.0
    r = rules["risk"]
    # The trader's own account limits (bad week, pause, stop), once tradebot.paper.logic has them.
    enforced, limit_reason, size_mult = False, None, 1.0
    try:
        from tradebot.paper import logic
        if hasattr(logic, "account_limits"):
            limit_reason, size_mult = logic.account_limits(t.groupby("date")["net_usd"].sum().to_dict(), start, today, r)
            enforced = True
    except Exception:  # noqa: BLE001 - the dashboard must never break on a trader change
        enforced, limit_reason, size_mult = False, None, 1.0
    wins = int((t["net_usd"] > 0).sum())
    n = len(t)
    pct = (t["net_usd"] / (t["entry_price"].astype(float) * t["qty"].astype(float)) * 100) if n else pd.Series(dtype=float)
    return dict(
        name=name, min_score=scfg.get("min_score"), start=start, balance=round(balance, 2), day_start=round(day_start, 2),
        realised_today=round(realised_today, 2), net_total=round(balance - start, 2),
        return_pct=round((balance / start - 1) * 100, 2), trades=n, trades_today=int((t["date"] == today).sum()),
        wins=wins, win_rate=round(wins / n * 100, 1) if n else None,
        avg_net_usd=round(t["net_usd"].mean(), 2) if n else None,
        avg_net_pct=round(pct.mean(), 3) if n else None,
        fees_total=round(t["fees_usd"].astype(float).sum(), 2),
        open=len(opens), open_risk=round(open_risk, 2),
        halt=dict(limit=round(halt_limit, 2), used=round(halt_used, 2), pct_of_limit=round(halt_used / halt_limit * 100, 1) if halt_limit else 0,
                  halted=halt_used >= halt_limit, limit_pct=cfg["risk"]["daily_loss_halt_pct"]),
        worst_drop_pct=round(max(worst, dd), 2),
        drawdown=dict(peak=round(peak, 2), pct=round(dd, 2), pause_pct=r["pause_drawdown_pct"], stop_pct=r["stop_drawdown_pct"],
                      enforced=enforced, reason=limit_reason, size_multiplier=size_mult),
    )


# --- optional live data -------------------------------------------------------------
def alpaca_get(path: str, params=None, base="https://data.alpaca.markets"):
    k, s = os.environ.get("APCA_API_KEY_ID"), os.environ.get("APCA_API_SECRET_KEY")
    if not (k and s):
        return None
    try:
        r = requests.get(base + path, params=params, timeout=15,
                         headers={"APCA-API-KEY-ID": k, "APCA-API-SECRET-KEY": s})
        r.raise_for_status()
        return r.json()
    except requests.RequestException:
        return None


def latest_prices(symbols: list[str]) -> dict[str, float]:
    if not symbols:
        return {}
    j = alpaca_get("/v2/stocks/trades/latest", {"symbols": ",".join(symbols), "feed": "iex"}) or {}
    return {s: float(v["p"]) for s, v in (j.get("trades") or {}).items()}


def today_opens(symbols: list[str], day: str) -> dict[str, float]:
    """Today's opening price per stock from Alpaca's IEX daily bar (only when that bar is for `day`). The official
    open is recorded by the switcher's step after the close; this is the live stand-in until then."""
    if not symbols:
        return {}
    j = alpaca_get("/v2/stocks/snapshots", {"symbols": ",".join(symbols), "feed": "iex"}) or {}
    out = {}
    for sym, v in (j if isinstance(j, dict) else {}).items():
        bar = (v or {}).get("dailyBar") or {}
        if str(bar.get("t", ""))[:10] == day and bar.get("o"):
            out[sym] = float(bar["o"])
    return out


def market_clock() -> dict | None:
    j = alpaca_get("/v2/clock", base="https://paper-api.alpaca.markets")
    if not j:
        return None
    return dict(is_open=j.get("is_open"), next_open=j.get("next_open"), next_close=j.get("next_close"))


def server_runs(state: Path | None, limit=20) -> list[dict]:
    """The trading server's own run list (paper-log server/jobs/runs.json, docs/server-jobs.md): the passes it ran
    for real. Used when the dashboard is built on the server, where there is no GitHub token."""
    if state is None:
        return []
    try:
        runs = json.loads((state / "server" / "jobs" / "runs.json").read_text())
    except (OSError, ValueError):
        return []
    return [r for r in runs if r.get("job") == "pass" and r.get("mode") == "primary"][:limit]


def workflow_runs(limit=20, state: Path | None = None) -> list[dict]:
    tok, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not (tok and repo):
        return server_runs(state, limit)
    try:
        r = requests.get(f"https://api.github.com/repos/{repo}/actions/workflows/paper-trader.yml/runs",
                         params={"per_page": limit}, timeout=15,
                         headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"})
        r.raise_for_status()
    except requests.RequestException:
        return []
    runs = [dict(id=w["id"], status=w["status"], conclusion=w["conclusion"], event=w["event"],
                 started_at=w.get("run_started_at") or w["created_at"], updated_at=w["updated_at"], url=w["html_url"])
            for w in r.json().get("workflow_runs", [])]
    # This file is built inside a run, so GitHub still lists that run as in progress and the dashboard
    # would show the previous run's result for 15 minutes. Use the trading step's own outcome instead.
    me, outcome = os.environ.get("GITHUB_RUN_ID"), os.environ.get("TRADER_OUTCOME")
    if me and outcome in ("success", "failure"):
        for w in runs:
            if str(w["id"]) == me:
                w.update(status="completed", conclusion=outcome)
    return runs


# --- the data file ------------------------------------------------------------------
def build(state: Path, cfg: dict, rules: dict, now: pd.Timestamp | None = None, live: bool = True) -> dict:
    now = (now or pd.Timestamp.now(tz="UTC")).tz_convert(NY)
    st = json.loads((state / "state.json").read_text()) if (state / "state.json").exists() else {"positions": []}
    positions = st.get("positions", [])
    tp = state / "trades.csv"
    trades = pd.read_csv(tp) if tp.exists() and tp.stat().st_size else pd.DataFrame()
    if trades.empty:
        trades = pd.DataFrame(columns=["sleeve", "symbol", "date", "entry_time", "entry_price", "qty", "entry_method",
                                       "exit_time", "exit_price", "exit_reason", "gross_usd", "fees_usd", "net_usd",
                                       "score", "matched_to"])
    days = sorted(p.name for p in (state / "days").glob("*") if p.is_dir()) if (state / "days").exists() else []
    log_day = days[-1] if days else now.date().isoformat()
    today = now.date().isoformat()

    sleeves = {name: sleeve_block(name, s, trades, positions, today, cfg, rules) for name, s in cfg["sleeves"].items()}

    # open positions, valued at the latest IEX trade where we can get one
    px = latest_prices(sorted({p["symbol"] for p in positions})) if live else {}
    tp_pct = cfg["strategy"]["target_pct"]
    pos_out = []
    for p in positions:
        last = px.get(p["symbol"])
        pos_out.append(dict(
            sleeve=p["sleeve"], symbol=p["symbol"], qty=p["qty"], entry=p["entry"], stop=p["stop_price"],
            target=round(p["entry"] * (1 + tp_pct / 100), 2), ratchet_pct=None if p.get("ratchet") is None else round(p["ratchet"] * 100, 2),
            entry_time=ny_iso(p["date"], p.get("entry_time")), score=p.get("score"), matched_to=p.get("matched_to"),
            entry_method=p.get("entry_method"), last=last,
            unrealised_usd=None if last is None else round((last - p["entry"]) * p["qty"], 2),
            unrealised_pct=None if last is None else round((last / p["entry"] - 1) * 100, 2),
            risk_usd=round(max(0.0, (p["entry"] - p["stop_price"]) * p["qty"]), 2)))

    # closed trades and the running total per sleeve
    tr = trades.copy()
    tr_out = []
    for r in tr.itertuples():
        tr_out.append(dict(sleeve=r.sleeve, symbol=r.symbol, date=r.date, entry_at=ny_iso(r.date, r.entry_time),
                           exit_at=ny_iso(r.date, r.exit_time), entry=num(r.entry_price, 4), exit=num(r.exit_price, 4),
                           qty=int(r.qty), reason=r.exit_reason, gross=num(r.gross_usd), fees=num(r.fees_usd), net=num(r.net_usd),
                           net_pct=num(float(r.net_usd) / (float(r.entry_price) * float(r.qty)) * 100, 3),
                           score=num(r.score, 1), matched_to=None if pd.isna(r.matched_to) else r.matched_to,
                           entry_method=r.entry_method))
    tr_out.sort(key=lambda x: (x["date"], x["exit_at"] or ""))
    equity = {name: [dict(date=None, at=None, balance=s["start"])] for name, s in sleeves.items()}
    for t in tr_out:
        if t["sleeve"] in equity:
            equity[t["sleeve"]].append(dict(date=t["date"], at=t["exit_at"], balance=round(equity[t["sleeve"]][-1]["balance"] + (t["net"] or 0), 2)))

    # pairs: each strategy trade beside its random match
    pairs = []
    for t in tr_out:
        if t["sleeve"] == "reclaim70":
            m = next((x for x in tr_out if x["sleeve"] == "random" and x["matched_to"] == t["symbol"] and x["date"] == t["date"]), None)
            pairs.append(dict(date=t["date"], strategy=t["symbol"], strategy_net=t["net"], strategy_pct=t["net_pct"],
                              random=m and m["symbol"], random_net=m and m["net"], random_pct=m and m["net_pct"]))

    # day by day: signals, decisions and reasons
    history, reasons_all, last_pass, last_error, safety_events = [], Counter(), None, None, []
    events_today: list[dict] = []
    for d in days:
        ev = read_events(state / "days" / d)
        sig = [e for e in ev if e["kind"] == "signal"]
        probs = [e for e in ev if e["kind"] in PROBLEM_KINDS]
        for e in sig:
            if e.get("decision") == "skip":
                reasons_all[reason_key(e.get("why"))] += 1
        for e in probs:
            reasons_all[f"{e['kind']}: {reason_key(e.get('why') or e.get('note') or e.get('status'))}"] += 1
        for e in ev:
            why = str(e.get("why") or e.get("note") or "")
            if e["kind"] == "error":
                safety_events.append(dict(at=e["at"], kind="Error", symbol=e.get("symbol"), text=why[:200]))
            elif why.startswith("daily loss halt"):
                safety_events.append(dict(at=e["at"], kind="Blocked buy", symbol=e.get("symbol"), text=why))
            elif e["kind"] in ("unresolved", "sell_fallback_market"):
                safety_events.append(dict(at=e["at"], kind="Order problem", symbol=e.get("symbol"), text=f"{e.get('what', 'sell')}: {why or e.get('status', '')}"))
        passes = [e for e in ev if e["kind"] == "pass"]
        if passes:
            last_pass = passes[-1]
        errs = [e for e in ev if e["kind"] == "error"]
        if errs:
            last_error = {k: errs[-1].get(k) for k in ("at", "note", "symbol")}
        if last_error and last_pass and str(last_pass.get("at", "")) > str(last_error.get("at", "")):
            last_error = None          # a clean pass since then: the error stays in the safety log, not the banner
        dt = trades[trades["date"] == d]
        history.append(dict(date=d, passes=len(passes), signals=len(sig), buys=sum(e.get("decision") == "buy" for e in sig),
                            entries=sum(e["kind"] == "entry" for e in ev), problems=len(probs), errors=len(errs),
                            net={s: round(float(dt.loc[dt["sleeve"] == s, "net_usd"].astype(float).sum()), 2) for s in cfg["sleeves"]}))
        if d == log_day:
            events_today = ev

    sig_today = [e for e in events_today if e["kind"] == "signal"]
    reasons_today = Counter(reason_key(e.get("why")) if e.get("decision") == "skip" else "bought" for e in sig_today)
    for e in events_today:
        if e["kind"] in PROBLEM_KINDS:
            reasons_today[f"{e['kind']}: {reason_key(e.get('why') or e.get('note') or e.get('status'))}"] += 1
    feed = [slim(e) for e in events_today if e["kind"] not in ("pass", "scan")][-150:]
    passes_today = [dict(at=e["at"], bar=e.get("bar"), open=e.get("open")) for e in events_today if e["kind"] == "pass"][-40:]

    # today's scores
    scores = None
    sp = state / "days" / log_day / "scores.csv"
    if sp.exists():
        sc = pd.read_csv(sp)
        sc["eligible"] = sc["eligible"].astype(str) == "True"
        el = sc[sc["eligible"]].sort_values("score", ascending=False)
        min_score = cfg["sleeves"].get("reclaim70", {}).get("min_score", 70)
        scores = dict(date=log_day, score_date=str(sc["score_date"].iloc[0]) if "score_date" in sc and len(sc) else None,
                      total=len(sc), eligible=int(sc["eligible"].sum()), qualifying=int((el["score"] >= min_score).sum()),
                      min_score=min_score,
                      buckets={b: int(((el["score"] >= lo) & (el["score"] < hi)).sum())
                               for b, lo, hi in [("90+", 90, 999), ("80-89", 80, 90), ("70-79", 70, 80), ("60-69", 60, 70), ("<60", -999, 60)]},
                      top=[dict(symbol=r.symbol, score=num(r.score, 1), close=num(r.close), dollar_vol_m=num(r.dollar_vol / 1e6, 1))
                           for r in el.head(max(30, min(80, int((el["score"] >= min_score).sum())))).itertuples()])

    # the live 15-minute scan (every stock, rewritten each pass); absent before the trader writes it
    scan = None
    cp = state / "days" / log_day / "scan.csv"
    if cp.exists():
        try:
            sv = pd.read_csv(cp).sort_values("live_score", ascending=False, kind="stable")
            has_op = "opportunity" in sv.columns
            min_score = cfg["sleeves"].get("reclaim70", {}).get("min_score", 70)
            st_col = sv["status"].astype(str)
            scan = dict(
                as_of=ny_iso(log_day, f"{sv['as_of_ny'].iloc[0]}:00") if len(sv) else None, min_score=min_score, stocks=len(sv),
                live_qualifying=int((sv["live_score"] >= min_score).sum()), evening_qualifying=int((sv["evening_score"] >= min_score).sum()),
                dropped_waiting=int((st_col == "dropped, waiting for reclaim").sum()), reclaimed=int((st_col == "reclaimed").sum()),
                # short keys keep ~500 rows small: symbol, live, evening, change, price, day %, vs VWAP %, lowest vs VWAP %, status, traded
                rows=[dict(s=r.symbol, l=num(r.live_score, 1), e=num(r.evening_score, 1), c=num(r.score_change, 1), p=num(r.price),
                           d=num(r.day_change_pct), v=num(r.vs_vwap_pct), lv=num(r.lowest_vs_vwap_pct),
                           st={"watching": "w", "dropped, waiting for reclaim": "d", "reclaimed": "r"}.get(str(r.status), "w"),
                           t=str(r.traded).strip().lower() in ("true", "yes"),
                           # crawler news in the last 24 hours: count, labels, dilution warnings (newer logs only)
                           **({k: v for k, v in dict(n=int(r.news_24h or 0), nl=_txt(r.news_labels), nw=_txt(r.news_warnings)).items() if v}
                              if "news_24h" in sv.columns else {}),
                           # trading days are not counted: calendar days to the next earnings date the crawler holds
                           **(dict(ed=int(r.earnings_in_days)) if "earnings_in_days" in sv.columns and pd.notna(r.earnings_in_days) else {}),
                           **(dict(h=True) if "halted_24h" in sv.columns and _txt(r.halted_24h) == "yes" else {}),
                           # the trader's own opportunity label ("1 reclaimed with a high score", ...) and distance back to VWAP
                           **(dict(op=None if pd.isna(r.opportunity) or not str(r.opportunity).strip() else str(r.opportunity),
                                   tr=num(r.to_reclaim_pct)) if has_op else {}))
                      for r in sv.itertuples()])
        except Exception as e:  # noqa: BLE001 - a malformed scan file must not take the dashboard down
            scan = dict(error=f"{type(e).__name__}: {e}"[:200])

    # pre-market gappers (09:00-09:29 New York passes, docs/paper-trading.md); absent on days before it existed
    premarket = None
    pp = state / "days" / log_day / "premarket.csv"
    if pp.exists():
        try:
            pv = pd.read_csv(pp)
            g = cfg.get("premarket", {}).get("gapper_pct", 3.0)
            pr = pv[pv["gap_pct"].notna()]
            premarket = dict(
                as_of=ny_iso(log_day, f"{pv['as_of_ny'].iloc[0]}:00") if len(pv) else None, stocks=len(pv), priced=len(pr),
                gapper_pct=g, up=int((pr["gap_pct"] >= g).sum()), down=int((pr["gap_pct"] <= -g).sum()),
                rows=[dict(s=r.symbol, e=num(r.evening_score, 1), pc=num(r.prev_close), p=num(r.premarket_price), g=num(r.gap_pct),
                           at=None if pd.isna(r.price_time_ny) else str(r.price_time_ny), dv=num(r.premarket_dollar_volume_k, 0),
                           **({k: v for k, v in dict(n=int(r.news_24h or 0), nl=_txt(r.news_labels), nw=_txt(r.news_warnings)).items() if v}),
                           **(dict(ed=int(r.earnings_in_days)) if pd.notna(r.earnings_in_days) else {}))
                      for r in pr.head(40).itertuples()])
        except Exception as e:  # noqa: BLE001 - a malformed file must not take the dashboard down
            premarket = dict(error=f"{type(e).__name__}: {e}"[:200])

    # the scoring system in words, rebuilt from the live settings; remembers when it last changed
    scoring = None
    try:
        from tradebot.scoring.describe import describe
        scoring = describe(rules, cfg)
        prev = {}
        pf = state / "dashboard" / "data.json"
        if pf.exists():
            try:
                prev = (json.loads(pf.read_text()).get("scoring") or {})
            except (json.JSONDecodeError, OSError):
                prev = {}
        same = prev.get("fingerprint") == scoring["fingerprint"]
        scoring["changed_at"] = prev.get("changed_at") if same else (pd.Timestamp.now(tz="UTC").isoformat() if prev.get("fingerprint") else None)
        scoring["first_seen_at"] = prev.get("first_seen_at") or pd.Timestamp.now(tz="UTC").isoformat()
    except Exception as e:  # noqa: BLE001 - never lose the dashboard over the description
        scoring = dict(error=f"{type(e).__name__}: {e}"[:200], checks=[])

    runs = workflow_runs(state=state) if live else []
    return clean(dict(
        version=1, generated_at=pd.Timestamp.now(tz="UTC").isoformat(), log_day=log_day,
        market=market_clock() if live else None,
        bot=dict(last_pass_at=last_pass and last_pass["at"], last_bar=last_pass and last_pass.get("bar"),
                 last_error=last_error, runs=runs,
                 actions_url=(f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/actions/workflows/paper-trader.yml"
                              if live and os.environ.get("GITHUB_REPOSITORY") else None), schedule="every 15 minutes, 14:01 to 21:01 UK (pre-market scan from 14:01, trading from the 14:30 open)"),
        rules=dict(strategy="VWAP reclaim, evening score 70+", drop_pct=cfg["strategy"]["drop_below_vwap_pct"],
                   target_pct=tp_pct, ratchet_step_pct=cfg["strategy"]["ratchet_step_pct"], stop_pct=cfg["strategy"]["stop_pct"],
                   trade_size_usd=cfg["orders"]["trade_size_usd"],
                   # which score gates a buy: "evening" (last night's) or "live" (recalculated each pass)
                   score_source=str(cfg["strategy"].get("score_source", "evening")), size_cap_pct=round(cfg["orders"]["displayed_size_cap"] * 100),
                   quote_max_age_s=cfg["orders"]["quote_max_age_s"], excluded=rules["universe"]["excluded_symbols"]),
        sleeves=sleeves, positions=pos_out, trades=tr_out[-200:], equity=equity, pairs=pairs[-100:],
        scores=scores, scan=scan, premarket=premarket, scoring=scoring, today=dict(date=log_day, signals=len(sig_today), reasons=dict(reasons_today.most_common()), feed=feed, passes=passes_today),
        safety_events=safety_events[-40:], verdict_trades=30, pass_mark_pct=rules.get("pass_marks", {}).get("min_avg_profit_per_trade_pct", 0.5),
        reasons_all=dict(reasons_all.most_common(20)), history=history[-60:],
        analysis=read_analysis(state),
        overseer=read_overseer(state),
        execution=read_execution(state),
        research=read_research(state),
        shadow_strategies=read_feed(state, "shadow_review"),
        switcher=switcher_block(state, live, now, rules["universe"]["excluded_symbols"]),
        daily_review=read_feed(state, "daily_review"),
        news_tracker=read_feed(state, "news_tracker_review"),
        squeeze=squeeze_block(state, now, live),
        short_book=short_book_block(state),
        research_signals=read_feed(state, "signals_review"),
        situations=read_feed(state, "situation_review"),
        fill_sim=read_feed(state, "fill_sim_review"),
        news=news_block(state, now, set(sc["symbol"]) if scores else set(), rules["universe"]["excluded_symbols"]),
    ))


def _txt(x) -> str:
    return "" if x is None or (isinstance(x, float) and pd.isna(x)) else str(x).strip()


def news_block(state: Path, now: pd.Timestamp, universe: set, excluded=()) -> dict | None:
    """The news crawler's feed as stored by tradebot.crawler.run: health, backdrop, watchlist, signals."""
    root = state / "crawler"
    f = root / "latest.json"
    if not f.exists():
        return None
    try:
        from tradebot.crawler import news as cn
        j = json.loads(f.read_text())
        utc = now.tz_convert("UTC")
        sigs = [s for s in cn.read_signals(root, utc, 3) if s.get("ticker") not in set(excluded)]
        slim_sig = lambda s: dict(at=s.get("first_seen_at"), s=s.get("ticker"), label=s.get("label") or s.get("type"),  # noqa: E731
                                  title=_txt(s.get("title"))[:160], url=s.get("url"), source=s.get("source"), trust=s.get("trust"),
                                  fb=s.get("float_bucket"), warn=s.get("warnings") or [], lc=s.get("large_cap"),
                                  cap=s.get("market_cap"), ins=s.get("insider"), weak=cn.weak(s), conf=bool(s.get("confirmed")),
                                  halt=(s.get("data") or {}).get("reason") if s.get("type") == "trading-halt" else None,
                                  first=(s.get("context_7d") or {}).get("first_in_7d"), ours=s.get("ticker") in universe)
        tags = cn.tags(root, utc, universe)
        h, m, th, wl, oc = (j.get(k) or {} for k in ("health", "market", "themes", "watchlist", "outcomes"))
        en = cn.earnings(root, utc)
        return dict(
            fetched_at=j.get("fetched_at"), configured=j.get("configured", True), feed=cn.feed_state(root, utc),
            health=dict(ok=bool(h.get("ok")), reasons=h.get("reasons") or [],
                        collectors=[dict(name=c.get("name"), status=c.get("status"), age=c.get("age_minutes")) for c in h.get("collectors") or []],
                        supporting=[dict(name=c.get("name"), status=c.get("status"), error=_txt(c.get("last_error"))[:120]) for c in h.get("supporting") or []]),
            earnings=dict(dates_ok=en["dates_ok"], at=j.get("earnings_at"),
                          items=[dict(s=k, **v) for k, v in sorted(en["by_symbol"].items(), key=lambda kv: (kv[1]["days_away"], kv[0]))
                                 if k not in set(excluded)][:80]),
            backfill=j.get("backfill"),
            errors=j.get("errors") or [], shape_problems=j.get("shape_problems") or [],
            market=dict(regime=m.get("regime"), indexes=m.get("indexes") or [], movers=m.get("movers_today") or {}) if m else None,
            themes=dict(hot=th.get("hot") or [], list=[dict(theme=t.get("theme"), movers=t.get("movers"), avg=t.get("avg_percent_change"),
                                                              low_float=t.get("low_float"), tickers=(t.get("tickers") or [])[:12])
                                                         for t in (th.get("themes") or [])[:10]]) if th else None,
            watchlist=dict(date=wl.get("date"), count=wl.get("count"), items=[
                dict(s=i.get("ticker"), score=i.get("score"), shares=i.get("shares"), bucket=i.get("bucket"), move=i.get("move"),
                     flags=i.get("flags") or [], catalysts=[dict(label=c.get("label"), title=_txt(c.get("title"))[:140], url=c.get("url"))
                                                            for c in (i.get("catalysts") or [])[:3]])
                for i in (wl.get("items") or [])[:25]]) if wl else None,
            outcomes=dict(days=oc.get("days"), at=j.get("outcomes_at"), by_label=(oc.get("by_label") or [])[:25],
                          # close-to-close results for $1bn+ companies: the bot's own kind of stock
                          daily_large=[o for o in (oc.get("daily_by_label") or []) if o.get("size") == "large"][:25],
                          # the same close-to-close measure grouped by how reliable the source is (high, medium, low)
                          daily_trust=(oc.get("daily_by_trust") or [])[:6]) if oc else None,
            signals=[slim_sig(s) for s in sigs[-120:]][::-1], signals_3d=len(sigs),
            # the bot's own stocks (the scored universe) that the crawler has news on
            ours=[dict(s=k, **{x: v[x] for x in ("n_24h", "n_7d", "labels", "warnings", "latest", "latest_at", "latest_url", "weak_24h", "halted_24h", "confirmed")})
                  for k, v in sorted(tags.items(), key=lambda kv: (-kv[1]["n_24h"], -kv[1]["n_7d"])) if k not in set(excluded) and v["n_7d"]][:60])
    except Exception as e:  # noqa: BLE001 - the dashboard must never break on the news feed
        return dict(error=f"{type(e).__name__}: {e}"[:200])


def short_book_block(state: Path) -> dict | None:
    """The short book paper runner (tradebot.shorts.run): the book, its sleeve, open and closed shorts, decisions."""
    try:
        cfg = yaml.safe_load(open(ROOT / "config" / "shorts.yaml"))
        root = state / "shorts"
        book, tr = cfg["book"], cfg["trade"]
        start = float(cfg["sleeves"][book["sleeve"]]["start_balance_usd"])
        st = json.loads((root / "state.json").read_text()) if (root / "state.json").exists() else {"positions": []}
        f = root / "trades.csv"
        t = pd.read_csv(f) if f.exists() and f.stat().st_size else pd.DataFrame()
        net = float(pd.to_numeric(t["net_usd"], errors="coerce").sum()) if len(t) else 0.0
        pcts = (pd.to_numeric(t["net_usd"], errors="coerce") / (pd.to_numeric(t["entry_price"], errors="coerce") * pd.to_numeric(t["qty"], errors="coerce")) * 100) if len(t) else pd.Series(dtype=float)
        feed, why = [], Counter()
        days = sorted(p for p in (root / "days").iterdir() if p.is_dir())[-15:] if (root / "days").exists() else []
        for d in days:
            ev = d / "events.jsonl"
            if not ev.exists():
                continue
            for line in ev.read_text().splitlines():
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if e.get("kind") in ("signal", "entry", "exit", "error", "unresolved", "reject"):
                    feed.append({"date": d.name, **{k: e.get(k) for k in ("time", "kind", "symbol", "part", "decision", "why", "note", "qty", "entry",
                                                                           "stop_price", "exit_date", "exit_reason", "exit_price", "net_usd", "borrow_fee_pct")
                                                    if e.get(k) is not None}})
                if e.get("kind") == "signal":
                    why["shorted" if e.get("decision") == "short" else (e.get("why") or "skipped").split(" (")[0][:60]] += 1
        sig = root / "days" / (days[-1].name if days else "") / "signals.csv"
        today = pd.read_csv(sig).to_dict("records") if days and sig.exists() and sig.stat().st_size > 5 else []
        return dict(strategy=book["strategy"], sleeve=book["sleeve"], parts=book["parts"], tested=(registry_get(book["strategy"]).get("tested") or {}),
                    rules=dict(size_pct=tr["size_pct_of_balance"], max_open=tr["max_open"], stop_pct=tr["disaster_stop_pct"],
                               borrow_rate=tr["borrow_rate_pct_year"], max_borrow=tr.get("max_borrow_pct_year")),
                    start=start, balance=round(start + net, 2), closed=int(len(t)), avg_pct=None if not len(pcts) else round(float(pcts.mean()), 2),
                    wins=int((pd.to_numeric(t["net_usd"], errors="coerce") > 0).sum()) if len(t) else 0,
                    positions=[{k: p.get(k) for k in ("symbol", "qty", "entry", "stop_price", "entry_date", "exit_date", "part", "borrow_rate_pct_year")}
                               for p in st.get("positions", [])],
                    trades=t.tail(60).where(t.tail(60).notna(), None).to_dict("records") if len(t) else [],
                    signals_date=days[-1].name if days else None, signals=today, why=dict(why.most_common()), feed=feed[-80:])
    except Exception:  # noqa: BLE001 - the dashboard must never break on this
        return None


def registry_get(name: str) -> dict:
    from tradebot.pipeline import registry
    return registry.get(name)


def squeeze_block(state: Path, now: pd.Timestamp, live: bool = True) -> dict | None:
    """The short-after-squeeze paper test (tradebot.squeeze.run): morning scan, two sleeves, borrow log."""
    root = state / "squeeze"
    if not root.exists():
        return None
    try:
        cfg = yaml.safe_load(open(ROOT / "config" / "squeeze.yaml"))
    except OSError:
        return None
    st = json.loads((root / "state.json").read_text()) if (root / "state.json").exists() else {"positions": []}
    tp = root / "trades.csv"
    tr = pd.read_csv(tp) if tp.exists() and tp.stat().st_size else pd.DataFrame()
    days = sorted(p.name for p in (root / "days").glob("*") if p.is_dir()) if (root / "days").exists() else []
    scan, scan_day = None, None
    for d in reversed(days):
        f = root / "days" / d / "scan.csv"
        if f.exists():
            scan_day = d
            sv = pd.read_csv(f, keep_default_na=False) if f.stat().st_size > 1 else pd.DataFrame()
            scan = dict(day=d, as_of=str(sv["as_of_ny"].iloc[0]) if len(sv) and "as_of_ny" in sv else None, rows=[
                dict(s=r.symbol, name=str(r.name)[:40], st=r.status, st2=r.status_2day, run=num(r.run_pct, 0), peak=num(r.peak, 4),
                     peak_date=r.peak_date, dsp=int(r.days_since_peak), last=num(r.last_close, 4), fp=num(r.from_peak_pct, 1),
                     kept=num(r.kept_of_gain_pct, 0) if str(r.kept_of_gain_pct) != "" else None, dv=num(r.dollar_vol_m, 1),
                     event=r.event_date, entry=r.entry_date or None, ok=str(r.price_ok) == "True",
                     sh=str(r.shortable) == "True", etb=str(r.easy_to_borrow) == "True")
                for r in sv.itertuples()] if len(sv) else [])
            break
    # decisions, all days: how often the borrow was there
    signals, borrow = [], Counter()
    for d in days:
        f = root / "days" / d / "events.jsonl"
        if not f.exists():
            continue
        for e in read_events(root / "days" / d):
            if e["kind"] in ("signal", "benchmark_pick", "entry", "exit", "reject", "unresolved", "error", "market_order"):
                signals.append({k: e[k] for k in ("at", "kind", "sleeve", "symbol", "decision", "why", "note", "qty", "entry", "stop_price",
                                                  "exit_date", "exit_price", "exit_reason", "net_usd", "run_pct", "matched_to", "how",
                                                  "shortable", "easy_to_borrow", "side", "status", "stop_pct") if e.get(k) is not None})
            if e["kind"] == "signal":
                borrow["shorted" if e.get("decision") == "short" else reason_key(e.get("why"))] += 1
    sleeves = {}
    for name, sc in cfg["sleeves"].items():
        t = tr[tr["sleeve"] == name] if len(tr) else tr
        net = t["net_usd"].astype(float) if len(t) else pd.Series(dtype=float)
        val = (t["entry_price"].astype(float) * t["qty"].astype(float)) if len(t) else pd.Series(dtype=float)
        sleeves[name] = dict(start=sc["start_balance_usd"], balance=round(sc["start_balance_usd"] + float(net.sum()), 2),
                             trades=int(len(t)), wins=int((net > 0).sum()),
                             avg_pct=num(float((net / val).mean() * 100), 2) if len(t) else None,
                             borrow=num(float(t["borrow_usd"].astype(float).sum()), 2) if len(t) else 0,
                             open=sum(p["sleeve"] == name for p in st.get("positions", [])))
    pos = st.get("positions", [])
    px = latest_prices(sorted({p["symbol"] for p in pos})) if live and pos else {}
    pos_out = [dict(sleeve=p["sleeve"], symbol=p["symbol"], qty=p["qty"], entry=p["entry"], stop=p["stop_price"],
                    entry_date=p["entry_date"], exit_date=p["exit_date"], run=p.get("run_pct"), matched_to=p.get("matched_to"),
                    last=px.get(p["symbol"]), unrealised_usd=None if px.get(p["symbol"]) is None else round((p["entry"] - px[p["symbol"]]) * p["qty"], 2),
                    unrealised_pct=None if px.get(p["symbol"]) is None else round((1 - px[p["symbol"]] / p["entry"]) * 100, 2))
               for p in pos]
    trades = [clean(dict(r._asdict())) for r in tr.drop(columns=[c for c in tr.columns if c.startswith("_")]).itertuples(index=False)] if len(tr) else []
    t, tc = cfg["trade"], cfg["stall"]
    return clean(dict(scan=scan, scan_day=scan_day, sleeves=sleeves, positions=pos_out, trades=trades[-100:],
                      feed=signals[-80:], borrow=dict(borrow.most_common()),
                      rules=dict(days=tc["days_without_new_high"], compare_days=tc["compare_days"], min_run_pct=round(cfg["find"]["min_run"] * 100),
                                 min_price=cfg["find"]["min_price"], hold_days=t["hold_days"], stop_cap_pct=t["stop_cap_pct"],
                                 size_pct=t["size_pct_of_balance"], max_open=t["max_open"], borrow_rate=t["borrow_rate_pct_year"])))


def read_analysis(state: Path) -> dict | None:
    """The post-day analyst's latest result (docs/post-day-analysis.md), or None before its first run."""
    f = state / "analysis" / "latest.json"
    try:
        return json.loads(f.read_text()) if f.exists() else None
    except (json.JSONDecodeError, OSError):
        return None


def read_research(state: Path) -> dict | None:
    """The nightly research loop's latest results (autolab/ on the paper log); proposals await James."""
    try:
        from tradebot.analyst import research
        return research.review(state)
    except Exception:  # noqa: BLE001 - the dashboard must never break on this
        return None


def switcher_block(state: Path, live: bool = True, now: pd.Timestamp | None = None, excluded=()) -> dict | None:
    """The strategy switcher's forward test, with the open book marked to the latest prices in market hours."""
    r = read_feed(state, "switcher_review")
    if not r:
        return None
    try:
        book = r.get("book") or []
        ny = (now or pd.Timestamp.now(tz="UTC")).tz_convert(NY)
        today = str(ny.date())
        px = latest_prices(sorted({b["symbol"] for b in book})) if live and book else {}
        fresh = sorted({b["symbol"] for b in book if b.get("entry") is None and b.get("entry_date") == today})
        opens = today_opens(fresh, today) if live and fresh and ny.time() >= pd.Timestamp("09:30").time() else {}
        for b in book:                                          # entered at today's open: no official open until tonight
            if b.get("entry") is None and b["symbol"] in opens:
                b["entry"], b["entry_live"] = round(opens[b["symbol"]], 4), True
        for b in book:
            p, e = px.get(b["symbol"]), b.get("entry")
            if p and e:                                         # entry is on today's price basis (adjusted), so they compare
                b["now"] = round(float(p), 4)
                b["now_pct"] = round((p / e - 1) * (-100 if b.get("side") == "short" else 100), 2)
                if b.get("last") and abs(p / b["last"] - 1) > 0.3 and not b.get("flag"):
                    b["flag"] = "large move since the last close; check for a split before trusting the live result"
                if b.get("account"):                            # what the account counts: from the 4 Dec close if carried in
                    from tradebot.pipeline import switcher
                    b["acct_now_pct"] = round(switcher._acct_pct(b.get("side"), b["now_pct"], b.get("start_open_pct")), 2)
        r["live_prices"] = bool(px)
        live_pnl(r, book, ny, state if px else None)
        opps = r.get("opportunities") or []
        ox = latest_prices(sorted({o["symbol"] for o in opps})) if live and opps else {}
        for o in opps:                                          # the Scanner: how far each has moved since the signal close
            p, c = ox.get(o["symbol"]), o.get("close")
            if p:
                o["now"] = round(float(p), 4)
                if c:
                    o["move_pct"] = round((p / c - 1) * 100, 2)
        if (state / "crawler" / "days").exists():               # crawler news that feeds the switcher (display only)
            from tradebot.pipeline import switch_news
            utc = (now or pd.Timestamp.now(tz="UTC")).tz_convert("UTC")
            switch_news.tag(opps, state / "crawler", utc)
            switch_news.tag(book, state / "crawler", utc)
            r["news_feeds"] = switch_news.feeds(state / "crawler", utc, r.get("parts"), excluded,
                                                held={x["symbol"] for x in opps + book})
    except Exception:  # noqa: BLE001 - the dashboard must never break on this
        pass
    return clean(r)


LIVE_FILE = "switch_live.csv"


def live_pnl(r: dict, book: list[dict], ny: pd.Timestamp, state: Path | None = None) -> None:
    """Each account's positions marked to the latest price: per position the GBP result (`pnl_gbp`, `pnl10_gbp`) and
    per account the value now (`account_live`, `account10_live`). The account value from the last close already
    holds each position's mark at that close (`open_pct`), so only the move since then is added; a position entered
    today counts from its entry. Before fees and borrow, which the step after the close charges.
    With `state` (live prices, market hours) one row per account position is added to shadow/switch_live.csv, so
    the intraday record is kept."""
    from tradebot.pipeline import switcher
    rows = []
    for key, flag, stake_col, pnl_col in (("account", "account", "stake_gbp", "pnl_gbp"), ("account10", "account10", "stake10_gbp", "pnl10_gbp")):
        a = r.get(key)
        if not isinstance(a, dict) or a.get("value_gbp") is None:
            continue
        move, n, priced = 0.0, 0, 0
        for b in book:
            stake = b.get(stake_col)
            if not b.get(flag) or not stake:
                continue
            n += 1
            now_pct = b.get("acct_now_pct", b.get("now_pct"))
            if now_pct is None:
                continue
            priced += 1
            b[pnl_col] = round(float(stake) * now_pct / 100, 2)
            base = switcher._acct_pct(b.get("side"), b.get("open_pct"), b.get("start_open_pct")) if b.get("open_pct") is not None else 0.0
            move += float(stake) * (now_pct - (base or 0.0)) / 100
        if priced:
            r[f"{key}_live"] = {"value_gbp": round(a["value_gbp"] + move, 2), "since_start_gbp": round((a.get("since_start_gbp") or 0) + move, 2),
                                "today_gbp": round(move, 2), "positions": n, "priced": priced, "at": ny.isoformat()}
    if state is None or not (pd.Timestamp("09:30").time() <= ny.time() <= pd.Timestamp("16:00").time()) or ny.weekday() >= 5:
        return
    for b in book:
        if not (b.get("account") or b.get("account10")) or b.get("now") is None:
            continue
        rows.append({"at": ny.strftime("%Y-%m-%d %H:%M"), "symbol": b["symbol"], "side": b.get("side"), "part": b.get("part"),
                     "entry_date": b.get("entry_date"), "entry": b.get("entry"), "entry_live": bool(b.get("entry_live")),
                     "price": b.get("now"), "pct": b.get("acct_now_pct", b.get("now_pct")),
                     "stake_gbp": b.get("stake_gbp") if b.get("account") else None, "pnl_gbp": b.get("pnl_gbp"),
                     "stake10_gbp": b.get("stake10_gbp") if b.get("account10") else None, "pnl10_gbp": b.get("pnl10_gbp"),
                     "account_gbp": (r.get("account_live") or {}).get("value_gbp"),
                     "account10_gbp": (r.get("account10_live") or {}).get("value_gbp")})
    if rows:
        f = Path(state) / "shadow" / LIVE_FILE
        f.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_csv(f, mode="a", index=False, header=not f.exists() or f.stat().st_size == 0)


def read_feed(state: Path, name: str) -> dict | None:
    """Shadow strategies (shadow/) or the weekly patterns loop (daily_review/); see tradebot.analyst.feeds."""
    try:
        from tradebot.analyst import feeds
        return getattr(feeds, name)(state)
    except Exception:  # noqa: BLE001 - the dashboard must never break on this
        return None


def read_execution(state: Path) -> dict | None:
    """Fill quality so far (docs/execution-quality.md): average cost against the quote, by side and strategy."""
    try:
        from tradebot import execution
        return execution.summary(state)
    except Exception:  # noqa: BLE001 - the dashboard must never break on this
        return None


def read_overseer(state: Path) -> dict:
    """The overseer's latest check and the kill switch as it stands now (docs/overseer.md)."""
    from tradebot import control
    f = state / "overseer" / "latest.json"
    try:
        d = json.loads(f.read_text()) if f.exists() else {}
    except (json.JSONDecodeError, OSError):
        d = {}
    return dict(checked_at=d.get("checked_at"), mode=d.get("mode"), status=d.get("status"), findings=d.get("findings") or [],
                passes_today=d.get("passes_today"), open_trades=d.get("open_trades"), halt=control.status(state))


def reason_key(why) -> str:
    """Group reasons that differ only by numbers (e.g. 'score 63.0 below 70' -> 'score below 70')."""
    if not why:
        return "no reason given"
    w = str(why)
    if w.startswith("score ") and " below " in w:
        return "score below " + w.split(" below ")[-1]
    if w.startswith("daily loss halt"):
        return "daily loss halt"
    if w.startswith("settled cash"):
        return "not enough settled cash"
    if w.startswith("size cap"):
        return "size cap (10% of shown shares)"
    if w.startswith("max open positions"):
        return "max open positions"
    if w.startswith("max new trades"):
        return "max new trades today"
    return w[:80]


def slim(e: dict) -> dict:
    keep = ("at", "kind", "sleeve", "symbol", "decision", "why", "note", "score", "late", "qty", "entry", "exit_price",
            "exit_reason", "net_usd", "stop", "stop_price", "level_pct", "matched_to", "how", "limit", "method", "status", "vwap", "close")
    return {k: e[k] for k in keep if k in e and e[k] is not None}


# --- publishing ---------------------------------------------------------------------
def _cf():
    tok, acc = os.environ.get("CLOUDFLARE_API_TOKEN"), os.environ.get("CLOUDFLARE_ACCOUNT_ID")
    if not (tok and acc):
        return None, None
    return {"Authorization": f"Bearer {tok}"}, f"https://api.cloudflare.com/client/v4/accounts/{acc}/storage/kv/namespaces"


def kv_namespace_id(create: bool = False) -> str | None:
    """The id of the dashboard's KV namespace, optionally creating it (the deploy workflow does)."""
    h, base = _cf()
    if h is None:
        return None
    r = requests.get(base, params={"per_page": 100}, headers=h, timeout=20)
    r.raise_for_status()
    ns = next((n["id"] for n in r.json()["result"] if n["title"] == KV_NAMESPACE), None)
    if ns is None and create:
        r = requests.post(base, json={"title": KV_NAMESPACE}, headers=h, timeout=20)
        r.raise_for_status()
        ns = r.json()["result"]["id"]
    return ns


def publish_via_worker(data: dict) -> str | None:
    """On the trading server (no Cloudflare token): send the file to the dashboard Worker, which stores it in the
    same KV key (POST /api/push/dashboard, the server's IBKR_PUSH_TOKEN). None when that isn't set up either."""
    url, tok = os.environ.get("DASHBOARD_URL"), os.environ.get("IBKR_PUSH_TOKEN")
    if not (url and tok):
        return None
    r = requests.post(f"{url.rstrip('/')}/api/push/dashboard", data=json.dumps(data, separators=(",", ":")), timeout=30,
                      headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
    r.raise_for_status()
    return "published (via the Worker)"


def publish(data: dict) -> str:
    h, base = _cf()
    if h is None:
        return publish_via_worker(data) or "skipped: CLOUDFLARE_API_TOKEN / CLOUDFLARE_ACCOUNT_ID not set"
    ns = kv_namespace_id()
    if ns is None:
        return f"skipped: KV namespace {KV_NAMESPACE} not found (run the 'Deploy dashboard' workflow first)"
    r = requests.put(f"{base}/{ns}/values/{KV_KEY}", data=json.dumps(data, separators=(",", ":")),
                     headers={**h, "Content-Type": "application/json"}, timeout=20)
    r.raise_for_status()
    return "published"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="paper-log")
    ap.add_argument("--out", default=None, help="write the JSON here (default <state>/dashboard/data.json)")
    ap.add_argument("--config", default=str(ROOT / "config" / "paper.yaml"))
    ap.add_argument("--publish", action="store_true", help="also write it to the dashboard's Cloudflare KV store")
    ap.add_argument("--offline", action="store_true", help="no Alpaca or GitHub calls")
    ap.add_argument("--kv-id", action="store_true", help="print the KV namespace id (creating it if missing) and exit")
    a = ap.parse_args()
    if a.kv_id:
        ns = kv_namespace_id(create=True)
        if not ns:
            print("CLOUDFLARE_API_TOKEN / CLOUDFLARE_ACCOUNT_ID not set", file=sys.stderr)
            return 1
        print(ns)
        return 0
    state = Path(a.state)
    data = build(state, yaml.safe_load(open(a.config)), load_rulebook(), live=not a.offline)
    out = Path(a.out) if a.out else state / "dashboard" / "data.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=1))
    print(f"wrote {out}")
    if a.publish:
        try:
            print("dashboard:", publish(data))
        except requests.RequestException as e:   # never fail the trading job over the dashboard
            print(f"dashboard: publish failed ({e})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
