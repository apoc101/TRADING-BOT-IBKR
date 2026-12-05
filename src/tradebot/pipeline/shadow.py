"""Shadow strategies: research near misses followed forward on live data. Records only, never orders.

Nightly after the US close (post-day-analysis workflow). For every strategy at ladder `shadow` in
config/strategies.yaml, this step:
  1. builds a short daily panel of every active US stock from Alpaca (adjusted and raw, ~55 sessions),
  2. runs the research code itself on it (research/autolab or research/newsevents Family.signal), so the
     bots and the research loop share one definition and nothing is rewritten by hand,
  3. writes each signal on today's bar as a setup in days/<date>/setups.jsonl (entry at the next open,
     like the backtest), one open setup per strategy and stock,
  4. scores every earlier setup once its holding period has passed, with the research engine's own
     simulator (next-open entry, gap-aware stops, IBKR Tiered fees, spread, borrow for shorts),
  5. writes shadow/setups.csv (every setup and its result) and shadow/latest.json + latest.md.

A strategy that needs data the bots don't have yet (`needs: [live_sec_feed]`) or whose research code
isn't on main is listed as waiting and produces nothing. Promotion from shadow to paper is a rule
change: a PR with James's OK. The data is the free Alpaca feed: today's daily bar is read 20+ minutes
after the close, so the 15-minute SIP hold-back doesn't apply.
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from tradebot.config import load_rulebook
from tradebot.pipeline import decide, registry, setups

ROOT = Path(__file__).resolve().parents[3]
SOURCES = {"autolab": ROOT / "research" / "autolab", "newsevents": ROOT / "research" / "newsevents"}
LOOKBACK_DAYS = 80              # calendar days: ~21 sessions of warm-up (20-day volume) + 20-day holds to score
COLS = ["strategy", "family", "tier", "side", "symbol", "signal_date", "hold", "stop", "params", "status",
        "entry_date", "days", "gross_pct", "net_pct", "scored_on"]
WAITING_FOR = {"live_sec_feed": "a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)",
               "extended_hours_data": "pre-market bars in the nightly step (research/autolab extended.py)"}


# ---------- research code ----------
def _research_path():
    for p in SOURCES.values():
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))


def family(source: str, name: str):
    """The research Family object, or None if that code isn't on this branch."""
    _research_path()
    mod = {"autolab": "families", "newsevents": "news_families"}[source]
    try:
        m = importlib.import_module(mod)
    except ImportError:
        return None
    return getattr(m, "BY_NAME", {}).get(name) or next((f for f in getattr(m, "FAMILIES", []) if f.name == name), None)


def params_for(spec: dict) -> dict | None:
    """Explicit settings, or `ledger`: the walk-forward pick for the latest test year in the research ledger."""
    p = spec.get("params")
    if isinstance(p, dict):
        return p
    ledger = SOURCES[spec["source"]] / "ledger" / "ideas.jsonl"
    if not ledger.exists():
        return None
    pick = None
    for line in ledger.read_text().splitlines():
        r = json.loads(line) if line.strip() else {}
        if r.get("family") == spec["family"] and r.get("tier") == spec["tier"] and r.get("picks"):
            pick = r["picks"][max(r["picks"], key=int)]
    return pick


def plan(reg: dict | None = None) -> list[dict]:
    """Every shadow strategy with its research Family, settings, and whether it can run tonight."""
    reg = reg if reg is not None else registry.load()
    out = []
    for name, s in reg.items():
        if s.get("ladder") != "shadow" or not s.get("research"):
            continue
        spec = s["research"]
        fam = family(spec["source"], spec["family"])
        p = params_for(spec) if fam else None
        missing = [n for n in s.get("needs") or [] if n in WAITING_FOR]
        if fam is None:
            why = f"research code for {spec['family']} is not on main yet"
        elif getattr(fam, "signal", None) is None:            # brings its own trades() (intraday or pre-market data)
            why = f"{spec['family']} uses its own simulator and data, which the nightly step can't run yet"
        elif p is None:
            why = f"no settings for {spec['family']} {spec['tier']} in the research ledger"
        elif missing:
            why = "waiting for " + " and ".join(WAITING_FOR[n] for n in missing)
        else:
            why = None
        out.append(dict(strategy=name, spec=spec, fam=fam, params=p, side=s.get("side"), needs=s.get("needs") or [],
                        tested=(s.get("tested") or {}).get("net_pct_per_trade"), waiting=why))
    return out


# ---------- data ----------
def panel(now: pd.Timestamp, extra: set[str] = frozenset()) -> tuple[dict, set[str]]:
    """Daily bars for every active US common stock (plus `extra`): adjusted OHLCV and the raw close.

    Kept on the runner's disk for 3 hours, so the news tracker step after this one reuses the same download."""
    _research_path()
    import pickle
    import time

    import data as ad                                          # research/autolab/data.py

    cache = ad.CACHE / "live_panel.pkl"
    if cache.exists() and time.time() - cache.stat().st_mtime < 3 * 3600:
        p, funds, have = pickle.loads(cache.read_bytes())
        if set(extra) <= have:
            return p, funds
    p, funds = _download(now, extra, ad)
    try:
        ad.CACHE.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(pickle.dumps((p, funds, set(p["close"].columns))))
    except OSError:
        pass
    return p, funds


def _download(now: pd.Timestamp, extra: set[str], ad, days: int = LOOKBACK_DAYS) -> tuple[dict, set[str]]:
    ad.symbols()                                               # refreshes ~/.cache/autolab/assets.json (2 requests)
    assets = json.loads((ad.CACHE / "assets.json").read_text())
    active = {a["symbol"] for a in assets if a.get("status") == "active"}
    syms = sorted((set(ad.symbols()) & active) | set(extra))
    start = (now - pd.Timedelta(days=days)).strftime("%Y-%m-%dT00:00:00Z")
    end = (now - pd.Timedelta(minutes=16)).strftime("%Y-%m-%dT%H:%M:%SZ")     # free feed: SIP needs 15 minutes
    chunks = [syms[i:i + 100] for i in range(0, len(syms), 100)]
    from concurrent.futures import ThreadPoolExecutor
    got = {}
    for adj in ("all", "raw"):
        bars = {}
        with ThreadPoolExecutor(4) as ex:
            for g in ex.map(lambda c: ad._fetch(c, adj, start, end), chunks):
                bars.update(g)
        got[adj] = bars
    adj, raw = got["all"], got["raw"]
    keep = sorted(set(adj) & set(raw))
    adj, raw = {s: adj[s] for s in keep}, {s: raw[s] for s in keep}
    p = {k: ad._wide(adj, i) for i, k in enumerate(("open", "high", "low", "close", "volume"), start=1)}
    p["rclose"] = ad._wide(raw, 4).reindex(index=p["close"].index, columns=p["close"].columns)
    return p, ad.funds()


def market(p: dict, funds: set[str]):
    _research_path()
    from engine import Market
    return Market(p, funds)


# ---------- the step ----------
def _load_ledger(state: Path) -> pd.DataFrame:
    f = state / "shadow" / "setups.csv"
    if f.exists():
        return pd.read_csv(f, dtype={"symbol": str, "signal_date": str, "entry_date": str, "scored_on": str})
    return pd.DataFrame(columns=COLS)


def new_setups(mkt, plans: list[dict], ledger: pd.DataFrame, rules: dict, borrow: dict | None = None) -> tuple[list[dict], list[dict]]:
    """Signals on the panel's last day -> (setups for setups.jsonl, ledger rows). One open setup per strategy and stock."""
    day = str(mkt.dates[-1].date())
    out, rows = [], []
    for pl in plans:
        if pl["waiting"]:
            continue
        fam, tier, p = pl["fam"], pl["spec"]["tier"], pl["params"]
        try:
            sig = fam.sig(mkt, tier, p)[-1]
        except Exception as e:                                 # noqa: BLE001 - one broken idea must not stop the others
            pl["error"] = f"{type(e).__name__}: {e}"
            continue
        open_now = set(ledger.loc[(ledger["strategy"] == pl["strategy"]) & (ledger["status"] == "open"), "symbol"])
        for n in np.flatnonzero(sig):
            sym = str(mkt.cols[n])
            if sym in open_now:
                continue
            why_not = decide.excluded(sym, rules)
            ev = dict(signal_date=day, entry="next open", tier=tier, family=fam.name, params=p,
                      close=round(float(mkt.c[-1, n]), 4), raw_close=round(float(mkt.rc[-1, n]), 4),
                      dollar_vol_m=round(float(mkt.dollar_vol.iloc[-1, n]) / 1e6, 2), needs=pl["needs"])
            if pl["side"] == "short" and borrow is not None:
                ev["easy_to_borrow"] = borrow.get(sym)
            if why_not:
                ev["skipped"] = why_not
            out.append(setups.make(pl["strategy"], sym, pl["side"], eligible=not why_not,
                                   stop_pct=None if p.get("stop") is None else 100 * p["stop"], evidence=ev))
            if not why_not:
                rows.append(dict(strategy=pl["strategy"], family=fam.name, tier=tier, side=pl["side"], symbol=sym,
                                 signal_date=day, hold=p["hold"], stop=p.get("stop"), params=json.dumps(p), status="open"))
    return out, rows


def score(mkt, plans: list[dict], ledger: pd.DataFrame) -> pd.DataFrame:
    """Close out open setups whose holding period is now in the data, with the research simulator."""
    _research_path()
    from engine import simulate
    by_name = {pl["strategy"]: pl for pl in plans}
    col = {s: i for i, s in enumerate(mkt.cols)}
    today = str(mkt.dates[-1].date())
    led = ledger.copy()
    for i, r in led[led["status"] == "open"].iterrows():
        pl = by_name.get(r["strategy"])
        if pl is None or pl["fam"] is None:
            continue
        ti = mkt.dates.searchsorted(pd.Timestamp(r["signal_date"]))
        if r["symbol"] not in col or ti >= mkt.T or mkt.dates[ti] != pd.Timestamp(r["signal_date"]):
            if (mkt.dates[-1] - pd.Timestamp(r["signal_date"])).days > LOOKBACK_DAYS - 10:
                led.loc[i, ["status", "scored_on"]] = ["no data", today]
            continue
        hold = int(r["hold"])
        if ti + hold >= mkt.T:                                  # still inside its holding period
            continue
        rule = pl["fam"].rule(r["tier"], json.loads(r["params"]))
        tr = simulate(mkt, np.array([ti]), np.array([col[r["symbol"]]]), rule)
        if tr.empty:                                            # no bar on the entry day: never entered
            led.loc[i, ["status", "scored_on"]] = ["not entered", today]
            continue
        t = tr.iloc[0]
        led.loc[i, ["status", "entry_date", "days", "gross_pct", "net_pct", "scored_on"]] = [
            "closed", str(pd.Timestamp(t["entry_date"]).date()), int(t["days"]), round(100 * t["gross"], 3),
            round(100 * t["net"], 3), today]
    return led


def summary(plans: list[dict], ledger: pd.DataFrame, today_setups: list[dict], as_of: str, error: str | None = None) -> dict:
    rows = []
    for pl in plans:
        led = ledger[ledger["strategy"] == pl["strategy"]]
        closed = led[led["status"] == "closed"]
        net = pd.to_numeric(closed["net_pct"], errors="coerce")
        rows.append(dict(strategy=pl["strategy"], family=pl["spec"]["family"], tier=pl["spec"]["tier"], side=pl["side"],
                         needs=pl["needs"], status="waiting" if pl["waiting"] else "error" if pl.get("error") else "running",
                         waiting_for=pl["waiting"], error=pl.get("error"),
                         params=pl["params"], backtest_net_pct=pl["tested"],
                         since=None if led.empty else str(led["signal_date"].min()),
                         setups=int(len(led)), open=sorted(led.loc[led["status"] == "open", "symbol"].tolist()),
                         closed=int(len(closed)), net_pct=None if closed.empty else round(float(net.mean()), 3),
                         wins=int((net > 0).sum()),
                         today=[s["symbol"] for s in today_setups if s["strategy"] == pl["strategy"] and s["eligible"]]))
    return dict(as_of=as_of, error=error, strategies=rows,
                note="Records only. Shadow strategies never trade; promotion to paper needs a PR and James's OK.")


def report_md(s: dict) -> str:
    f = lambda x: "-" if x is None else f"{x:+.2f}%"
    lines = [f"# Shadow strategies ({s['as_of']})", "", s["note"], ""]
    if s.get("error"):
        lines += [f"**This run failed:** {s['error']}", ""]
    lines += ["| Strategy | Tier | Side | Status | Since | Closed | Net/trade | Wins | Backtest | Open | New tonight |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in s["strategies"]:
        st = r["status"] if not r["waiting_for"] else f"waiting: {r['waiting_for']}"
        lines.append(f"| {r['strategy']} | {r['tier']} | {r['side']} | {st} | {r['since'] or '-'} | {r['closed']} | "
                     f"{f(r['net_pct'])} | {r['wins']} | {f(r['backtest_net_pct'])} | {', '.join(r['open'][:8]) or '-'} | "
                     f"{', '.join(r['today'][:8]) or '-'} |")
    return "\n".join(lines) + "\n"


def _borrow(state: Path, day: str) -> dict | None:
    try:
        from tradebot.data import borrow                       # daily snapshot from the analyst workflow (PR 42)
        b = borrow.load(state, day)
        return None if b is None else {str(k): bool(v) for k, v in zip(b["symbol"], b["easy_to_borrow"])}
    except Exception:                                          # noqa: BLE001 - no snapshot yet: flag left out
        return None


def market_open() -> bool:
    import requests
    _research_path()
    import data as ad
    r = requests.get("https://paper-api.alpaca.markets/v2/clock", headers=ad._headers(), timeout=30)
    r.raise_for_status()
    return bool(r.json()["is_open"])


def run(state: Path, now: pd.Timestamp | None = None, build=panel, is_open=market_open) -> dict | None:
    """One nightly pass. Returns None (and changes nothing) while the market is open or if tonight's pass already ran:
    the analyst workflow fires at 20:20 and 21:20 UTC to cover summer and winter time."""
    now = now or pd.Timestamp.now(tz="UTC")
    state = Path(state)
    out_dir = state / "shadow"
    prev = None
    try:
        prev = json.loads((out_dir / "latest.json").read_text())
    except (OSError, ValueError):
        pass
    if prev and not prev.get("error") and prev.get("as_of") == str(now.tz_convert("America/New_York").date()):
        print("Shadow strategies already ran tonight.")
        return None
    if is_open():
        print("Market still open; shadow strategies run after the close.")
        return None
    out_dir.mkdir(parents=True, exist_ok=True)
    plans = plan()
    ledger = _load_ledger(state)
    rules = load_rulebook()
    ny_today = str(now.tz_convert("America/New_York").date())
    todays: list[dict] = []
    err = None
    if any(not pl["waiting"] for pl in plans):
        try:
            p, funds = build(now, set(ledger.loc[ledger["status"] == "open", "symbol"]))
            mkt = market(p, funds)
            as_of = str(mkt.dates[-1].date())
            ledger = score(mkt, plans, ledger)
            if as_of == ny_today:                              # no new setups on a holiday or from stale data
                todays, rows = new_setups(mkt, plans, ledger, rules, _borrow(state, ny_today))
                if rows:
                    ledger = pd.concat([ledger, pd.DataFrame(rows)], ignore_index=True)
                day_dir = state / "days" / ny_today
                day_dir.mkdir(parents=True, exist_ok=True)
                setups.record(day_dir, todays, now.tz_convert("America/New_York"))
        except Exception as e:                                 # noqa: BLE001 - records only; report and carry on
            err = f"{type(e).__name__}: {e}"
    ledger.reindex(columns=COLS).to_csv(out_dir / "setups.csv", index=False)
    s = summary(plans, ledger, todays, ny_today, err)
    (out_dir / "latest.json").write_text(json.dumps(s, indent=1, default=str))
    (out_dir / "latest.md").write_text(report_md(s))
    return s


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--state", default="paper-log")
    a = ap.parse_args()
    s = run(Path(a.state))
    if s is None:
        return
    print(report_md(s))
    if s.get("error"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
