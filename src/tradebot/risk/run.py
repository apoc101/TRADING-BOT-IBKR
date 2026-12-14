"""Book risk step: measure every book the bots keep against config/book_risk.yaml. Records only.

Books:
  forward_account   the strategy switcher's forward-test account (real stakes, GBP)
  forward_all       every open forward-test position, each counted at one notional stake (a "full book" view)
  alpaca_paper      the Alpaca paper sleeves (state.json)
  ibkr_paper        the IBKR paper sleeves (ibkr/state.json)

Each position gets its situation event and size tier from situations/latest.json and its sector from the
S&P 500 reference file, or from SEC industry codes for other stocks (tradebot.risk.sic). Stocks that move together come from risk/clusters.json, rebuilt once a day after the
close with --clusters (one Alpaca daily-bars request for the open names).

Output: <state>/risk/book.json, and a line in risk/breaches.jsonl the first time a book goes over a cap each day.

    python -m tradebot.risk.run --state paper-log [--clusters]
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import pandas as pd

from tradebot.risk import book

NY = "America/New_York"


def _json(f: Path, default=None):
    try:
        return json.loads(Path(f).read_text())
    except (OSError, ValueError):
        return default


def _paper_cfg(name: str) -> dict:
    import yaml
    try:
        return yaml.safe_load((book.ROOT / "config" / name).read_text()) or {}
    except OSError:
        return {}


def _sleeve_book(state_file: Path, cfg: dict) -> list[dict]:
    """Paper positions as % of their own sleeve's starting balance."""
    out = []
    sleeves = cfg.get("sleeves") or {}
    for p in (_json(state_file, {}) or {}).get("positions") or []:
        start = (sleeves.get(p.get("sleeve")) or {}).get("start_balance_usd")
        try:
            pct = 100 * float(p["entry"]) * abs(float(p["qty"])) / float(start)
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            continue
        out.append({"symbol": p["symbol"], "side": p.get("side") or "buy", "pct": round(pct, 2),
                    "strategy": p.get("sleeve") or ""})
    return out


def books(state: Path, cfg: dict) -> dict[str, list[dict]]:
    sw = _json(state / "shadow" / "switch.json", {}) or {}
    value = (sw.get("account") or {}).get("value_gbp")
    acct, full = [], []
    for p in sw.get("book") or []:
        base = {"symbol": p["symbol"], "side": p.get("side") or "buy", "strategy": p.get("part") or "",
                "tier": "micro" if p.get("tier") == "micro" else ""}
        full.append({**base, "pct": float(cfg.get("notional_stake_pct", 5))})
        if p.get("account") and p.get("stake_gbp") and value:
            acct.append({**base, "pct": round(100 * float(p["stake_gbp"]) / float(value), 2)})
    return {"forward_account": acct, "forward_all": full,
            "alpaca_paper": _sleeve_book(state / "state.json", _paper_cfg("paper.yaml")),
            "ibkr_paper": _sleeve_book(state / "ibkr" / "state.json", _paper_cfg("paper.yaml"))}


def decorate(positions: list[dict], situations: dict[str, dict]) -> list[dict]:
    from tradebot.risk import sic
    sec = {**sic.by_ticker(), **book.sectors()}           # S&P 500 sectors first; SEC industry codes for the rest
    out = []
    for p in positions:
        s = situations.get(p["symbol"], {})
        out.append({**p, "sector": sec.get(p["symbol"], ""), "event": s.get("event", ""),
                    "tier": p.get("tier") or s.get("tier", "")})
    return out


def build_clusters(state: Path, symbols: list[str], cfg: dict, now: pd.Timestamp, fetch=None) -> dict:
    """Rebuild risk/clusters.json from daily bars (split-adjusted closes). Raises nothing: a failed download
    keeps yesterday's file, and its age shows in book.json."""
    c = cfg["correlation"]
    out = _json(state / "risk" / "clusters.json", {}) or {}
    symbols = sorted(set(symbols))
    if len(symbols) < 2:
        return out
    try:
        if fetch is None:
            from tradebot.pipeline.switcher import fetch_bars
            headers = {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}
            fetch = lambda syms, a, b: fetch_bars(syms, a, b, "all", headers, tries=3)
        end = now.tz_convert(NY).normalize().tz_localize(None)
        start = end - pd.Timedelta(days=int(c["lookback_days"] * 1.6) + 5)
        upto = (now - pd.Timedelta(minutes=20)).strftime("%Y-%m-%dT%H:%M:%SZ")      # the free feed refuses the last 15 minutes
        bars = {}
        for i in range(0, len(symbols), 100):
            bars.update(fetch(symbols[i:i + 100], start.strftime("%Y-%m-%d"), upto))
        closes = pd.DataFrame({s: pd.Series(v[1][:, 3], index=pd.to_datetime(v[0])) for s, v in bars.items()})
        rets = closes.sort_index().pct_change().tail(int(c["lookback_days"]))
        groups = book.clusters(rets, float(c["threshold"]), int(c["min_days"]))
        out = {"as_of": end.strftime("%Y-%m-%d"), "symbols": len(closes.columns), "threshold": c["threshold"],
               "lookback_days": c["lookback_days"], "groups": groups}
        (state / "risk").mkdir(parents=True, exist_ok=True)
        (state / "risk" / "clusters.json").write_text(json.dumps(out, indent=1))
    except Exception as e:                                # records only: never fail the run over a download
        print(f"Clusters not rebuilt ({type(e).__name__}: {e}); keeping the last file.")
    return out


def one_pass(state: Path, now: pd.Timestamp | None = None, clusters: bool = False, fetch=None) -> dict:
    state = Path(state)
    now = now or pd.Timestamp.now(tz="UTC")
    cfg = book.config()
    day = now.tz_convert(NY).strftime("%Y-%m-%d")
    sit = {r["sym"]: r for r in (_json(state / "situations" / "latest.json", {}) or {}).get("rows") or []}
    bs = books(state, cfg)
    if clusters:
        cl = build_clusters(state, [p["symbol"] for b in bs.values() for p in b], cfg, now, fetch)
    else:
        cl = _json(state / "risk" / "clusters.json", {}) or {}
    groups = cl.get("groups") or []
    out = {"updated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "date": day, "enforce": bool(cfg.get("enforce")),
           "caps": cfg["caps"], "clusters_as_of": cl.get("as_of"), "books": {},
           "note": "Records only: nothing is blocked or resized. Sector: S&P 500 file, else the nearest sector for the SEC industry code (approximate)."}
    seen = {(b.get("date"), b.get("book"), b.get("cap"), b.get("group")) for b in _lines(state / "risk" / "breaches.jsonl")}
    new = []
    for name, positions in bs.items():
        pos = decorate(positions, sit)
        br = book.breaches(pos, cfg["caps"], groups)
        out["books"][name] = {**book.exposures(pos), "cluster": book.cluster_exposure(pos, groups), "breaches": br}
        for b in br:
            if (day, name, b["cap"], b["group"]) not in seen:
                new.append({"date": day, "time": now.tz_convert(NY).strftime("%H:%M"), "book": name, **b})
    d = state / "risk"
    d.mkdir(parents=True, exist_ok=True)
    (d / "book.json").write_text(json.dumps(out, indent=1))
    if new:
        with open(d / "breaches.jsonl", "a") as fh:
            for b in new:
                fh.write(json.dumps(b) + "\n")
    out["new_breaches"] = new
    return out


def _lines(f: Path) -> list[dict]:
    try:
        return [json.loads(x) for x in Path(f).read_text().splitlines() if x.strip()]
    except (OSError, ValueError):
        return []


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--state", required=True)
    ap.add_argument("--clusters", action="store_true", help="rebuild the moves-together groups (once a day, after the close)")
    a = ap.parse_args()
    out = one_pass(Path(a.state), clusters=a.clusters)
    for name, b in out["books"].items():
        over = "; ".join(f"{x['cap']} {x['group']} {x['pct']}% (cap {x['limit']}%)".replace("  ", " ") for x in b["breaches"]) or "inside every cap"
        print(f"{name}: {b['positions']} positions, long {b['long']}%, short {b['short']}%. {over}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
