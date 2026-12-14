"""More inputs to the nightly review. All are suggestions only and never change a rule.

shadow_review: the shadow strategies (src/tradebot/pipeline/shadow.py, paper-log shadow/latest.json).
  These are research near misses followed forward on live data, with no orders.
daily_review: the "Review strategies against live daily data" loop (paper-log daily_review/). James asked
  on 5 Dec 2026 for its weekly report to be in the pipeline (email later). It has weekly/latest.json with
  the week's patterns and nightly/latest.json with near-miss signals.
news_tracker_review: how stocks move after each kind of news (tradebot.newslab.tracker, analysis/news_tracker.json).
signals_review: the research loop's signals of the day (paper-log autolab/signals/latest.jsonl): every tested idea's
  new signals, open trades and trades closed in the last 45 days. Audit 11 Dec 2026: the one file the bots read.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

STALE_WEEKLY_DAYS = 9
STALE_NIGHTLY_DAYS = 4


def _load(p: Path):
    try:
        return json.loads(p.read_text()) if p.exists() else None
    except (ValueError, OSError):
        return None


def _age_days(p: Path, now: pd.Timestamp) -> float | None:
    try:
        return round((now.timestamp() - p.stat().st_mtime) / 86400, 1)
    except OSError:
        return None


def _f(x, d=2) -> str:
    return "-" if not isinstance(x, (int, float)) else f"{x:+.{d}f}%"


# ---------- shadow strategies ----------
def shadow_review(state: Path) -> dict | None:
    s = _load(Path(state) / "shadow" / "latest.json")
    if not s:
        return None
    rows = [r for r in s.get("strategies") or [] if isinstance(r, dict)]
    return {"as_of": s.get("as_of"), "error": s.get("error"), "strategies": rows,
            "running": sum(r.get("status") == "running" for r in rows),
            "waiting": sum(r.get("status") == "waiting" for r in rows),
            "new_tonight": {r["strategy"]: r.get("today") for r in rows if r.get("today")}}


def shadow_headlines(r: dict | None) -> list[str]:
    if not r:
        return []
    out = []
    if r.get("error"):
        out.append(f"SHADOW: tonight's shadow-strategy step failed ({r['error']}); setups were not recorded.")
    broken = [x for x in r.get("strategies", []) if x.get("status") == "error"]
    if broken:
        out.append("SHADOW: these shadow strategies failed tonight: "
                   + "; ".join(f"{x.get('strategy')} ({x.get('error')})" for x in broken))
    if r.get("new_tonight"):
        out.append("SHADOW: new setups tonight (records only, not traded): "
                   + "; ".join(f"{k} {', '.join(v[:5])}" for k, v in r["new_tonight"].items()))
    for x in r.get("strategies", []):
        if (x.get("closed") or 0) >= 30 and isinstance(x.get("net_pct"), (int, float)):
            out.append(f"SHADOW: {x['strategy']} has {x['closed']} forward trades at {x['net_pct']:+.2f}%/trade "
                       f"(backtest {_f(x.get('backtest_net_pct'))}); a promotion review is due (James decides).")
    return out


def shadow_report_lines(r: dict | None) -> list[str]:
    if not r:
        return []
    L = ["## Shadow strategies (research near misses on live data, records only)", "",
         f"As of {r.get('as_of')}: {r['running']} running, {r['waiting']} waiting for data or code."
         + (f" This run failed: {r['error']}." if r.get("error") else ""), "",
         "| Strategy | Tier | Side | Forward trades | Net/trade | Wins | Backtest | Open | New tonight |",
         "|---|---|---|---|---|---|---|---|---|"]
    for x in r["strategies"]:
        if x.get("status") != "running":
            continue
        L.append(f"| {x.get('strategy')} | {x.get('tier')} | {x.get('side')} | {x.get('closed', 0)} | {_f(x.get('net_pct'))} | "
                 f"{x.get('wins', 0)} | {_f(x.get('backtest_net_pct'))} | {', '.join((x.get('open') or [])[:6]) or '-'} | "
                 f"{', '.join((x.get('today') or [])[:6]) or '-'} |")
    waiting = [x for x in r["strategies"] if x.get("status") == "waiting"]
    if waiting:
        L += ["", "Waiting: " + "; ".join(f"{x.get('strategy')} ({x.get('waiting_for')})" for x in waiting) + "."]
    return L


# ---------- the daily/weekly review loop ----------
def daily_review(state: Path, now: pd.Timestamp | None = None) -> dict | None:
    base = Path(state) / "daily_review"
    wf, nf = base / "weekly" / "latest.json", base / "nightly" / "latest.json"
    weekly, nightly = _load(wf), _load(nf)
    if not weekly and not nightly:
        return None
    now = now or pd.Timestamp.now(tz="UTC")
    inbox = 0
    try:
        inbox = sum(1 for x in (base / "autolab_inbox.jsonl").read_text().splitlines() if x.strip())
    except OSError:
        pass
    wa, na = _age_days(wf, now) if weekly else None, _age_days(nf, now) if nightly else None
    return {"weekly": weekly if isinstance(weekly, dict) else None, "nightly": nightly if isinstance(nightly, dict) else None,
            "weekly_age_days": wa, "nightly_age_days": na,
            "weekly_stale": wa is not None and wa > STALE_WEEKLY_DAYS,
            "nightly_stale": na is not None and na > STALE_NIGHTLY_DAYS,
            "ideas_sent_to_research": inbox}


def _short(v, n=5) -> str:
    """A compact one-line view of whatever shape a field has (number, dict, list of dicts or strings)."""
    if isinstance(v, (int, float)):
        return f"{v:g}"
    if isinstance(v, dict):
        return ", ".join(f"{k} {_short(x, 3)}" for k, x in list(v.items())[:n])
    if isinstance(v, list):
        parts = []
        for x in v[:n]:
            if isinstance(x, dict):
                sym = x.get("sym") or x.get("symbol") or x.get("name") or x.get("tag") or ""
                val = next((x[k] for k in ("ret", "ret_pct", "move_pct", "net", "share", "n") if k in x), None)
                parts.append(f"{sym} {_short(val, 2)}".strip() if val is not None else str(sym or x))
            else:
                parts.append(str(x))
        return ", ".join(parts)
    return "" if v is None else str(v)


def daily_headlines(r: dict | None) -> list[str]:
    if not r:
        return []
    out = []
    w, n = r.get("weekly"), r.get("nightly")
    if w:
        bits = [f"week {w.get('week')}"]
        if w.get("index_returns") is not None:
            bits.append(f"indexes {_short(w['index_returns'], 3)}")
        if isinstance(w.get("no_news_share"), (int, float)):
            bits.append(f"moves with no news {w['no_news_share']:.0%}" if w["no_news_share"] <= 1 else f"moves with no news {w['no_news_share']:g}%")
        out.append("WEEKLY PATTERNS: " + "; ".join(bits))
    if n and n.get("near_miss_signals"):
        out.append(f"DAILY REVIEW: {len(n['near_miss_signals'])} near-miss signal(s) on {n.get('date')}: "
                   + _short(n["near_miss_signals"], 6))
    if r.get("weekly_stale"):
        out.append(f"DAILY REVIEW: the weekly report is {r['weekly_age_days']:.0f} days old; check its run.")
    if r.get("nightly_stale"):
        out.append(f"DAILY REVIEW: the nightly review is {r['nightly_age_days']:.0f} days old; check its run.")
    return out


def daily_report_lines(r: dict | None) -> list[str]:
    if not r:
        return []
    L = ["## Weekly patterns (live daily review, suggestions only)", ""]
    w = r.get("weekly")
    if w:
        L.append(f"Week {w.get('week')}" + (" (STALE)" if r.get("weekly_stale") else "") + ".")
        L.append("")
        for key, label in (("index_returns", "Indexes"), ("breadth", "Breadth"), ("up_movers", "Biggest risers"),
                           ("down_movers", "Biggest fallers"), ("by_tag", "By news tag"), ("by_ext", "By extension"),
                           ("by_shape", "By chart shape"), ("crawler_share", "Share the crawler flagged"),
                           ("crawler_lead_median_min", "Crawler lead, median minutes"), ("no_news_share", "Moves with no news"),
                           ("theme_words", "Themes")):
            if w.get(key) not in (None, [], {}):
                L.append(f"- {label}: {_short(w[key], 6)}")
    else:
        L.append("No weekly report yet.")
    n = r.get("nightly")
    if n:
        L += ["", f"Nightly ({n.get('date')}): {_short(n.get('new_signals'))} new signals, {_short(n.get('closed_today'))} closed, "
                  f"{_short(n.get('open'))} open, {_short(n.get('live_closed_trades_total'))} closed in total."]
    if r.get("ideas_sent_to_research"):
        L += ["", f"Ideas sent to the research loop so far: {r['ideas_sent_to_research']}."]
    return L


# ---------- news-type tracker ----------
def news_tracker_review(state: Path) -> dict | None:
    s = _load(Path(state) / "analysis" / "news_tracker.json")
    if not s or not isinstance(s, dict):
        return None
    return {"as_of": s.get("as_of"), "events": s.get("events"), "since": s.get("since"),
            "types": (s.get("types") or [])[:20], "standouts": (s.get("standouts") or [])[:10],
            "sent_to_research": s.get("sent_to_research") or []}


def news_tracker_headlines(r: dict | None) -> list[str]:
    if not r:
        return []
    out = []
    if r.get("sent_to_research"):
        out.append("NEWS TRACKER: patterns strong over several months sent to the research loop to be tested: "
                   + ", ".join(r["sent_to_research"]))
    if not r.get("standouts"):
        return out
    top = r["standouts"][:3]
    return out + ["NEWS TRACKER (descriptive): biggest differences within a news type: "
            + "; ".join(f"{c['tag']}, {c['trait']} {c['band']}: {c['shrunk']:+.1f}% {c['measure'].replace('x_', '')} vs "
                        f"{c['tag_mean']:+.1f}% for the type ({c['events']} events)" for c in top)]


def news_tracker_report_lines(r: dict | None) -> list[str]:
    if not r:
        return []
    L = ["## News-type tracker (how stocks move after each kind of news; descriptive)", "",
         f"{r.get('events') or 0:,} stock-days with news since {r.get('since')}, excess over SPY. "
         "Full tables: analysis/news_tracker.md.", "",
         "| Tag | Events | Gap at open | First day | Next day | 5 days |", "|---|---|---|---|---|---|"]
    for t in r["types"][:12]:
        L.append(f"| {t.get('tag')} | {t.get('events')} | {_f(t.get('x_gap_mean'))} | {_f(t.get('x_day_mean'))} | "
                 f"{_f(t.get('x_d1_mean'))} | {_f(t.get('x_d5_mean'))} |")
    if r["standouts"]:
        L += ["", "Biggest differences within a type (30+ events, shrunk toward the type average):", ""]
        L += [f"- {c['tag']}, {c['trait']} {c['band']}: {c['shrunk']:+.2f}% ({c['measure']}) vs {c['tag_mean']:+.2f}% "
              f"for the type, {c['events']} events" for c in r["standouts"][:8]]
    return L


# ---------- strategy switcher forward test ----------
def switcher_review(state: Path) -> dict | None:
    """The strategy switcher's forward test (tradebot.pipeline.switcher, paper-log shadow/switch.json). Records only."""
    s = _load(Path(state) / "shadow" / "switch.json")
    if not s or not isinstance(s, dict):
        return None
    keep = ("signal_date", "research_as_of", "conditions", "cell", "stale_conditions", "max_new", "picks", "skipped", "parts",
            "agreement", "finalized", "finalized_at", "entry_date", "book", "book_as_of", "record", "account", "account10", "start", "updated", "note", "opportunities", "near_rule",
            "benchmark", "finalized_late", "borrow_as_of", "borrow_live_as_of")
    out = {k: s.get(k) for k in keep}
    hist = _load(Path(state) / "autolab" / "switch_account.json")          # the research loop's backtested account, for context
    if isinstance(hist, dict):
        out["history"] = {k: hist.get(k) for k in ("trades_taken", "skipped_slots_full", "skipped_stock_already_held")}
    return out


def switcher_headlines(r: dict | None) -> list[str]:
    if not r:
        return []
    out = []
    a, rec, c = r.get("account") or {}, r.get("record") or {}, r.get("conditions") or {}
    picks = r.get("picks") or []
    when = f"tracked from the open on {r.get('entry_date')}" if r.get("finalized") else "lined up for the next open"
    out.append(f"SWITCHER (records only): conditions VIX {c.get('vix')}, S&P trend {c.get('spy_trend')}, movers {c.get('movers')}; "
               f"{sum(bool(p.get('on')) for p in r.get('parts') or [])} of {len(r.get('parts') or [])} strategies on; "
               + (f"{len(picks)} pick(s) {when}: " + ", ".join(f"{p['symbol']} {p['side']} ({p['strategy']} {p['tier']}"
                                                                  + ("" if p.get("account", True) else ", not taken by the account") + ")"
                                                                  for p in picks) if picks else "no new picks") + ".")
    if a:
        since = round(a["since_start_gbp"]) + 0                 # + 0 turns -0 into 0
        out.append(f"SWITCHER account: £{a['value_gbp']:,.0f} on £{a['paid_in_gbp']:,.0f} paid in ({since:+,} since the "
                   f"forward test began on 4 Dec), {a['open']} of {a['max_open']} slots in use; full record {rec.get('open', 0)} open, "
                   f"{rec.get('closed', 0)} closed at {_f(rec.get('net_pct'))} a trade.")
    w = r.get("account10")
    if a and w:
        out.append(f"SWITCHER 10-slot account (recorded only): £{w['value_gbp']:,.0f} ({round(w['since_start_gbp']) + 0:+,} since 4 Dec), "
                   f"{w['open']} of {w['max_open']} slots in use, against £{a['value_gbp']:,.0f} for the 5-slot account.")
    ag = r.get("agreement")
    if ag and ag["same"] < ag["parts_checked"]:
        out.append(f"SWITCHER: the bot's signals differ from the research loop's on {ag['parts_checked'] - ag['same']} of "
                   f"{ag['parts_checked']} strategies; check the data before trusting either.")
    if r.get("stale_conditions") and r.get("finalized"):
        out.append("SWITCHER: picks were fixed with an older research switch table (the research round after the close was missing).")
    return out


def switcher_report_lines(r: dict | None) -> list[str]:
    if not r:
        return []
    c, rec, a = r.get("conditions") or {}, r.get("record") or {}, r.get("account") or {}
    L = ["## Strategy switcher (forward test, records only)", "",
         f"Signals from the {r.get('signal_date')} close. Conditions: VIX {c.get('vix')}, S&P trend {c.get('spy_trend')}, movers {c.get('movers')}"
         + (" (older research table)" if r.get("stale_conditions") else "") + ".", ""]
    if a:
        since = round(a["since_start_gbp"]) + 0
        L += [f"Account (started at £2,000 on 4 Dec; 2.5% to 10% a position by expected result, 5 open at most): £{a['value_gbp']:,.0f} on "
              f"£{a['paid_in_gbp']:,.0f} paid in, {since:+,} since 4 Dec, {a['open']} of {a['max_open']} slots in use.", ""]
        w = r.get("account10")
        if w:
            L += [f"10-slot account (recorded only; same start, picks, stakes and skips, up to {w['max_open']} open): £{w['value_gbp']:,.0f}, "
                  f"{round(w['since_start_gbp']) + 0:+,} since 4 Dec, {w['open']} of {w['max_open']} slots in use, {w['closed']} closed.", ""]
    L += [f"Full record (every pick, no cap): started with {rec.get('started_with', 0)} positions; {rec.get('open', 0)} open, "
          f"{rec.get('closed', 0)} closed at {_f(rec.get('net_pct'))} a trade ({rec.get('wins', 0)} wins); "
          f"picks made live: {rec.get('new_picks', 0)}, closed {rec.get('new_closed', 0)} at {_f(rec.get('new_net_pct'))}.", ""]
    picks = r.get("picks") or []
    L.append(("Picks tracked from the open on " + str(r.get("entry_date")) if r.get("finalized") else "Picks for the next open")
             + (": none." if not picks else ": " + "; ".join(
                 f"{p['symbol']} {p['side']} from {p['strategy']} {p['tier']} (expected {_f(p.get('expected_net_pct'))}"
                 + ("" if p.get("account", True) else ", not taken by the account: " + str(p.get("account_why") or "no slot")) + ")"
                 for p in picks) + "."))
    book = r.get("book") or []
    if book:
        L += ["", "| Stock | Side | Strategy | Entered | Open result | Sessions left | Account |", "|---|---|---|---|---|---|---|"]
        for b in book:
            L.append(f"| {b.get('symbol')} | {b.get('side')} | {b.get('part')} {b.get('tier')} | {b.get('entry_date') or '-'} | "
                     f"{_f(b.get('open_pct'))} | {b.get('sessions_left', '-')} | {'yes' if b.get('account') else ''} |")
    off = [p for p in r.get("parts") or [] if p.get("wired") in ("not wired", "error")]
    if off:
        L += ["", "Not computed by the bot yet: " + "; ".join(f"{p['strategy']} {p['tier']} ({p.get('why')})" for p in off) + "."]
    by = rec.get("by_part") or []
    if by:
        L += ["", "Closed so far by strategy: " + "; ".join(f"{x['name']} {x['closed']} at {_f(x['net_pct'])}" for x in by) + "."]
    return L


# ---------- research signals of the day ----------
GOOD_VERDICTS = ("PROPOSE", "WATCH")
EXCLUDED = {"TJX"}


def _rows(p: Path) -> list[dict]:
    try:
        text = p.read_text()
    except OSError:
        return []
    out = []
    for line in text.splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if isinstance(r, dict):
            out.append(r)
    return out


def signals_review(state: Path) -> dict | None:
    """The research loop's signals file. status "new signal" = on the last close, entered at the next open; "open" =
    inside its hold; "closed today" / "closed" = exited (kept 45 days). `verdict` and `near_miss` say whether the idea
    passed, nearly passed or failed (absent in the first files). Records only: nothing here places a trade."""
    rows = [r for r in _rows(Path(state) / "autolab" / "signals" / "latest.jsonl") if str(r.get("sym", "")).upper() not in EXCLUDED]
    if not rows:
        return None
    has_verdict = any("verdict" in r or "near_miss" in r for r in rows)

    def promising(r):
        return r.get("verdict") in GOOD_VERDICTS or bool(r.get("near_miss"))

    new = [r for r in rows if r.get("status") == "new signal"]
    new.sort(key=lambda r: (not promising(r), r.get("verdict") != "PROPOSE", str(r.get("family")), str(r.get("sym"))))
    fam: dict = {}
    for r in rows:
        k = (r.get("family"), r.get("tier"))
        f = fam.setdefault(k, dict(family=k[0], tier=k[1], verdict=r.get("verdict"), near_miss=bool(r.get("near_miss")),
                                   new=0, open=0, closed=0, wins=0, net_sum=0.0))
        st = r.get("status")
        if st == "new signal":
            f["new"] += 1
        elif st == "open":
            f["open"] += 1
        elif st in ("closed", "closed today") and isinstance(r.get("net"), (int, float)):
            f["closed"] += 1
            f["wins"] += r["net"] > 0
            f["net_sum"] += r["net"]
    board = []
    for f in fam.values():
        f["net_pct"] = round(100 * f.pop("net_sum") / f["closed"], 2) if f["closed"] else None
        board.append(f)
    board.sort(key=lambda f: (-(f["closed"] >= 10), -(f["net_pct"] if f["net_pct"] is not None else -99)))
    keep = ("family", "tier", "sym", "side", "price", "signal_date", "verdict", "near_miss", "params")
    return dict(signal_date=max((str(r.get("signal_date") or "") for r in rows), default=None), has_verdict=has_verdict,
                counts={k: sum(r.get("status") == k for r in rows) for k in ("new signal", "open", "closed today", "closed")},
                new=[{k: r.get(k) for k in keep} for r in new][:60], new_promising=sum(promising(r) for r in new),
                ideas_with_new=len({(r.get("family"), r.get("tier")) for r in new}), board=board)


def signals_headlines(r: dict | None) -> list[str]:
    if not r:
        return []
    c = r["counts"]
    out = [f"SIGNALS (research loop, records only): {c['new signal']} new signal(s) on the {r['signal_date']} close from "
           f"{r['ideas_with_new']} idea(s)" + (f", {r['new_promising']} from ideas that passed or nearly passed" if r["has_verdict"] else "")
           + f"; {c['open']} trades open across all tested ideas."]
    tested = [f for f in r["board"] if f["closed"] >= 10 and f["net_pct"] is not None]
    if tested:
        b = tested[0]
        out.append(f"SIGNALS forward (last 45 days): best is {b['family']} {b['tier']} at {_f(b['net_pct'])} a trade over {b['closed']} closed "
                   f"({b['wins']} wins){' [' + b['verdict'] + ']' if b.get('verdict') else ''}.")
    return out


def signals_report_lines(r: dict | None) -> list[str]:
    if not r:
        return []
    c = r["counts"]
    L = ["## Research signals of the day (records only)", "",
         f"From the research loop's file for the {r['signal_date']} close: {c['new signal']} new, {c['open']} open, "
         f"{c['closed today']} closed today, {c['closed']} closed in the last 45 days."
         + ("" if r["has_verdict"] else " This file has no verdicts yet, so failed ideas are listed with the rest."), ""]
    if r["new"]:
        L.append("New signals (entered at the next open if an idea were live): " + "; ".join(
            f"{x['sym']} {'short' if (x.get('side') or 0) < 0 else 'long'} ({x['family']} {x['tier']}"
            + (f", {x['verdict']}" if x.get("verdict") else "") + (", near miss" if x.get("near_miss") else "") + ")"
            for x in r["new"][:25]) + ("; ..." if len(r["new"]) > 25 else "") + ".")
        L.append("")
    L += ["| Idea | Tier | Verdict | New | Open | Closed (45 d) | Net a trade | Wins |", "|---|---|---|---|---|---|---|---|"]
    for f in r["board"][:30]:
        L.append(f"| {f['family']} | {f['tier']} | {f.get('verdict') or ('near miss' if f.get('near_miss') else '-')} | {f['new']} | "
                 f"{f['open']} | {f['closed']} | {_f(f['net_pct'])} | {f['wins']} |")
    return L


# --- Situations and book risk (tradebot.situation, tradebot.risk; records only) ---

def situation_review(state: Path) -> dict | None:
    """Today's situations by event and each book against the caps (situations/latest.json, risk/book.json)."""
    sit, risk = _load(Path(state) / "situations" / "latest.json"), _load(Path(state) / "risk" / "book.json")
    if not sit and not risk:
        return None
    held = [r for r in (sit or {}).get("rows") or [] if r.get("source") in ("position", "forward_book", "setup")]
    return {"date": (sit or {}).get("date"), "cell": (sit or {}).get("cell"), "market": (sit or {}).get("market"),
            "stocks": (sit or {}).get("stocks", 0),
            "by_event": {e: len(v) for e, v in ((sit or {}).get("by_event") or {}).items()},
            "held_in_play": [{k: r.get(k) for k in ("sym", "source", "strategy", "event", "catalyst", "move", "tape")}
                             for r in held if r.get("event") != "quiet"],
            "books": {n: {"positions": b.get("positions"), "long": b.get("long"), "short": b.get("short"),
                          "breaches": b.get("breaches") or []} for n, b in ((risk or {}).get("books") or {}).items()},
            "enforce": bool((risk or {}).get("enforce")), "clusters_as_of": (risk or {}).get("clusters_as_of")}


def situation_headlines(r: dict | None) -> list[str]:
    if not r:
        return []
    out = []
    over = (r["books"].get("forward_account") or {}).get("breaches") or []
    if over:
        out.append("BOOK RISK (records only): the forward-test account is over " + ", ".join(
            f"{b['cap']}{' ' + b['group'] if b['group'] else ''} {b['pct']}% (cap {b['limit']}%)" for b in over) + ".")
    hot = [h for h in r["held_in_play"] if h["event"] in ("halt_reopen", "offering", "reverse_split", "earnings")]
    if hot:
        out.append("SITUATIONS: held or set up today and in a named event: " + ", ".join(f"{h['sym']} ({h['event']})" for h in hot[:8]) + ".")
    return out


def situation_report_lines(r: dict | None) -> list[str]:
    if not r:
        return []
    L = ["## Situations and book risk (records only)", ""]
    if r["stocks"]:
        L += [f"{r['stocks']} stocks labelled on {r['date']}; market cell {r['cell'] or 'unknown'}. "
              + ", ".join(f"{e} {n}" for e, n in r["by_event"].items()) + ".", ""]
    if r["held_in_play"]:
        L += ["| Stock | Why it is on the list | Strategy | Event | Catalyst | Move | Chart |", "|---|---|---|---|---|---|---|"]
        L += [f"| {h['sym']} | {h['source']} | {h['strategy'] or ''} | {h['event']} | {h['catalyst']} | {h['move'] or ''} | {h['tape'] or ''} |"
              for h in r["held_in_play"][:25]] + [""]
    for name, b in r["books"].items():
        if not b["positions"]:
            continue
        over = "; ".join(f"{x['cap']}{' ' + x['group'] if x['group'] else ''} {x['pct']}% against a cap of {x['limit']}%" for x in b["breaches"])
        L.append(f"- {name}: {b['positions']} positions, long {b['long']}%, short {b['short']}%. " + (f"Over: {over}." if over else "Inside every cap."))
    L += ["", "Nothing is blocked: the caps in config/book_risk.yaml are measured only until James switches them on."]
    return L


# --- Fill simulator (tradebot.fillsim; records only) ---

def fill_sim_review(state: Path) -> dict | None:
    try:
        from tradebot import fillsim
        return fillsim.summary(Path(state))
    except Exception:                                     # a malformed log must not stop the nightly report
        return None


def fill_sim_report_lines(r: dict | None) -> list[str]:
    if not r:
        return []
    L = ["## Simulated fills on the recorded bid and ask (records only)", "",
         f"Last 45 days to {r['last_date']}: {r['orders']} decisions, {r['with_quotes']} in stocks the recorder was streaming, "
         f"{r['filled']} filled ({r['fully_filled']} in full) under the 10% of displayed size cap."]
    if r["filled"]:
        L.append(f"Median cost against the mid {_f(r['median_cost_vs_mid_pct'])}, median spread {_f(r['median_spread_pct'])}, "
                 f"median time to finish {r['median_seconds_to_last']} s."
                 + (f" The paper broker's fills were kinder by a median {_f(r['paper_kinder_by_pct'])}." if r.get("paper_kinder_by_pct") is not None else ""))
    for n in r["not_filled"]:
        L.append(f"- Not filled: {n['date']} {n['symbol']} {n['side']}: {n['reason']}.")
    return L
