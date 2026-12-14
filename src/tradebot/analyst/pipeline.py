"""The daily review of every bot in the pipeline, not only the reclaim strategy (docs/post-day-analysis.md).

Reads what each bot already wrote to the log: the crawler reader, the squeeze test, the fill-quality log
(tradebot.execution) and the overseer. It only reports and suggests; like the rest of the analyst it
never changes a rule or a setting.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pandas as pd

from tradebot import control, execution


def _json(f: Path, default=None):
    try:
        return json.loads(f.read_text()) if f.exists() else default
    except (ValueError, OSError):
        return default


def _lines(f: Path) -> list[dict]:
    out = []
    for line in f.read_text().splitlines() if f.exists() else []:
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def crawler(state: Path) -> dict | None:
    c = _json(state / "crawler" / "latest.json")
    if not c:
        return None
    h = c.get("health") or {}
    return dict(configured=bool(c.get("configured")), healthy=h.get("ok"), reasons=(h.get("reasons") or [])[:3], last_read=c.get("fetched_at"),
                errors=(c.get("errors") or [])[:3], shape_problems=c.get("shape_problems") or [])


def squeeze(state: Path, day: str, scfg: dict) -> dict | None:
    root = state / "squeeze"
    if not root.exists():
        return None
    f = root / "trades.csv"
    t = pd.read_csv(f) if f.exists() and f.stat().st_size > 5 else pd.DataFrame(columns=["sleeve", "net_usd", "exit_date", "entry_price", "qty"])
    for c in ("net_usd", "entry_price", "qty"):
        if c in t:
            t[c] = pd.to_numeric(t[c], errors="coerce")
    sleeves = {}
    for sl, c in (scfg.get("sleeves") or {}).items():
        x = t[t["sleeve"] == sl]
        r = x["net_usd"] / (x["entry_price"] * x["qty"]) if len(x) else pd.Series(dtype=float)
        sleeves[sl] = dict(trades=int(len(x)), net_usd=round(float(x["net_usd"].sum()), 2), avg_net_pct=round(float(r.mean()) * 100, 2) if len(x) else None,
                           closed_today=int((x["exit_date"].astype(str) == day).sum()) if len(x) else 0,
                           balance=round(float(c["start_balance_usd"]) + float(x["net_usd"].sum()), 2))
    ev = _lines(root / "days" / day / "events.jsonl")
    sig = [e for e in ev if e.get("kind") == "signal"]
    skips = Counter(str(e.get("why") or "unknown").split(" (")[0] for e in sig if e.get("decision") == "skip" or e.get("why"))
    pos = (_json(root / "state.json", {}) or {}).get("positions", [])
    return dict(sleeves=sleeves, open=len(pos), open_symbols=sorted({p["symbol"] for p in pos}), signals_today=len(sig),
                entries_today=sum(e.get("kind") == "entry" for e in ev), skip_reasons=dict(skips.most_common(5)),
                errors=[str(e.get("note"))[:160] for e in ev if e.get("kind") == "error"][:3])


def fills(state: Path, day: str) -> dict | None:
    s = execution.summary(state)
    if not s:
        return None
    d = pd.read_csv(state / "fills.csv", dtype={"date": str})
    t = d[d["date"] == day]
    worst = None
    q = t[t["reference"] == "mid"]
    if len(q):
        w = q.loc[pd.to_numeric(q["cost_vs_ref_pct"], errors="coerce").idxmax()]
        worst = dict(symbol=w["symbol"], side=w["side"], cost_vs_mid_pct=round(float(w["cost_vs_ref_pct"]), 3), spread_pct=round(float(w["spread_pct"]), 3))
    return dict(all_time=s["all"], by_side=s["by_side"], by_strategy=s["by_strategy"], market_orders=s["market_orders"],
                today=dict(fills=int(len(t)), market_orders=int((t["order_type"] == "market").sum()),
                           cost_usd=round(float(pd.to_numeric(t["cost_usd"], errors="coerce").sum()), 2), worst=worst))


def overseer(state: Path, day: str) -> dict | None:
    rows = _lines(state / "days" / day / "overseer.jsonl")
    if not rows:
        return None
    found = Counter(f for r in rows for f in r.get("findings", []))
    h = control.status(state)
    still = set(rows[-1].get("findings", []))                  # a finding absent from the day's last check has cleared
    return dict(cleared=[k for k in found if k not in still], checks=len(rows), clear=sum(r.get("status") == "ok" for r in rows), alerts=[k for k in found if k.startswith("alert")][:6],
                warnings=[k for k in found if k.startswith("warn")][:6], halted=bool(h.get("halted")),
                halt_reason=h.get("reason") if h.get("halted") else None, halt_by=h.get("by") if h.get("halted") else None)


def funnel(events: list[dict]) -> dict:
    """Reclaim strategy: how many setups became decisions, orders and fills today, and where the rest went."""
    events = [e for e in events if e.get("sleeve") != "random"]           # the random benchmark's orders are not the strategy's
    sig = [e for e in events if e.get("kind") == "signal"]
    k = Counter(e.get("kind") for e in events)
    return dict(setups=len(sig), decided_buy=sum(e.get("decision") == "buy" for e in sig), filled=k["entry"], unfilled=k["unfilled"],
                no_usable_price=sum(e.get("kind") == "unresolved" and e.get("what") == "buy" for e in events), rejected_by_limits=k["reject"])


def suggestions(p: dict, cfg: dict) -> list[str]:
    """Plain observations for James. Suggestions only; nothing here changes a setting."""
    out = []
    f, o, s, c, fu = p.get("fills"), p.get("overseer"), p.get("squeeze"), p.get("crawler"), p.get("funnel") or {}
    lim = cfg.get("pipeline", {})
    if o:
        if o["halted"]:
            out.append(f"New trades are switched off ({o['halt_by']}: {o['halt_reason']}). Nothing trades until you switch it back on.")
        out += [f"Overseer {a}" for a in o["alerts"][:3]]
    if f and f["all_time"]["with_quote"] >= lim.get("min_fills_to_judge", 10):
        a = f["all_time"]
        if a["avg_cost_vs_mid_pct"] is not None and a["avg_cost_vs_mid_pct"] > lim.get("high_cost_vs_mid_pct", 0.15):
            out.append(f"Fills cost {a['avg_cost_vs_mid_pct']:.2f}% against the mid on average over {a['with_quote']} fills; "
                       "the backtests assume 0.05% a side. Worth testing passive limit orders, and checking again on IBKR's quotes.")
    if f and f["today"]["market_orders"]:
        out.append(f"{f['today']['market_orders']} order(s) today fell back to a market order (no usable quote, or the limit did not fill).")
    if fu.get("decided_buy") and fu["filled"] < fu["decided_buy"]:
        out.append(f"{fu['decided_buy'] - fu['filled']} of {fu['decided_buy']} buy decisions today did not become a trade "
                   f"(unfilled {fu['unfilled']}, no usable price {fu['no_usable_price']}, blocked by a limit {fu['rejected_by_limits']}).")
    if s and s["errors"]:
        out.append(f"Squeeze bot logged {len(s['errors'])} error(s): {s['errors'][0]}")
    if c and c["configured"] and (c["healthy"] is False or c["errors"] or c["shape_problems"]):
        out.append("News feed needs a look: " + "; ".join((c["reasons"] or []) + c["errors"] + [f"missing fields {', '.join(c['shape_problems'])}"] * bool(c["shape_problems"]))[:240])
    return out


def review(state: Path, day: str, events: list[dict], scfg: dict, cfg: dict) -> dict:
    p = {}
    for name, fn in (("crawler", lambda: crawler(state)), ("squeeze", lambda: squeeze(state, day, scfg)), ("fills", lambda: fills(state, day)),
                     ("overseer", lambda: overseer(state, day)), ("funnel", lambda: funnel(events))):
        try:
            p[name] = fn()
        except Exception as e:  # noqa: BLE001 - one unreadable log must not stop the nightly report
            p[name] = None
            p.setdefault("unread", []).append(f"{name}: {type(e).__name__}: {e}")
    p["suggestions"] = suggestions(p, cfg)
    return p


def report_lines(p: dict) -> list[str]:
    n = lambda x, nd=2: "n/a" if x is None else f"{x:+.{nd}f}"  # noqa: E731
    out = ["## The whole pipeline", ""]
    out += [f"- {s}" for s in p["suggestions"]] or ["Nothing needs your attention from the other bots."]
    out += ["", "| Bot | Today |", "|---|---|"]
    c = p.get("crawler")
    out.append("| Crawler | " + ("not set up" if not c or not c["configured"] else
                                 ("healthy" if c["healthy"] else "reports problems: " + "; ".join(c["reasons"]) if c["healthy"] is False else "read")
                                 + (f"; {len(c['errors'])} read error(s)" if c["errors"] else "")) + " |")
    fu = p.get("funnel") or {}
    out.append(f"| Setup and decision (reclaim) | {fu.get('setups', 0)} setups, {fu.get('decided_buy', 0)} buy decisions, {fu.get('filled', 0)} filled |")
    s = p.get("squeeze")
    if s:
        sl = "; ".join(f"{k} {v['trades']} trades ${v['net_usd']:+.2f}" for k, v in s["sleeves"].items())
        out.append(f"| Squeeze shorts | {s['signals_today']} signals, {s['entries_today']} new, {s['open']} open. All time: {sl} |")
    f = p.get("fills")
    if f:
        a, t = f["all_time"], f["today"]
        out.append(f"| Executor (fill quality) | {t['fills']} fills today costing ${t['cost_usd']:.2f} against the quote. All {a['fills']} fills: "
                   f"{n(a['avg_cost_vs_mid_pct'], 3)}% against the mid, {n(a['avg_cost_beyond_touch_pct'], 3)}% beyond the bid or ask, stops slipped {n(a['avg_stop_slip_pct'], 3)}% |")
    else:
        out.append("| Executor (fill quality) | no fills recorded yet |")
    o = p.get("overseer")
    out.append("| Overseer | " + (f"{o['clear']} of {o['checks']} checks clear" + (f"; {len(o['alerts'])} alert(s)" if o["alerts"] else "")
                                  + (f"; {len(o['warnings'])} warning(s)" if o["warnings"] else "") + ("; TRADING OFF" if o["halted"] else "") if o else "no checks logged") + " |")
    if s and s["skip_reasons"]:
        out += ["", "Squeeze signals not traded: " + "; ".join(f"{k} ({v})" for k, v in s["skip_reasons"].items()) + "."]
    if o and (o["alerts"] or o["warnings"]):
        gone = set(o.get("cleared") or [])
        out += [""] + [f"- Overseer {x}" + (" (earlier today; cleared by the day's last check)" if x in gone else "") for x in o["alerts"] + o["warnings"]]
    if p.get("unread"):
        out += ["", "Could not read: " + "; ".join(p["unread"])]
    return out + [""]
