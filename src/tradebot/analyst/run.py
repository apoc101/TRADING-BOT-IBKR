"""The post-day analyst. Runs once after each US session (GitHub Actions, post-day-analysis.yml).

1. Scorecard: each sleeve's results, strategy against the matched random benchmark, fills and plumbing.
2. Signal ledger: every reclaim (and dip) signal of the day at any score, traded or not, with what the
   bot knew at the time and how each exit would have turned out, plus a matched random stock.
   Appended to <state>/analysis/signals.csv. This is the data all learning is done on.
3. Learning loop (tradebot.analyst.learn): walk-forward re-test on 10 years of history plus the ledger,
   a challenger setting checked on a holdout, a drift check and feature checks.

It never edits config/paper.yaml. A change that passes every guard rail is written to
<state>/analysis/proposals.json as "awaiting James" and shown in the report, the email and the dashboard.

Usage: python -m tradebot.analyst.run --state paper-log [--date YYYY-MM-DD] [--no-fetch]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from tradebot.analyst import feeds, learn, pipeline, research, shadow
from tradebot.config import load_rulebook

NY = "America/New_York"
ROOT = Path(__file__).resolve().parents[3]
PROBLEMS = ("reject", "unresolved", "unfilled", "error", "sell_fallback_market")


# --- reading the paper log ------------------------------------------------------------
def read_events(day_dir: Path) -> list[dict]:
    f = day_dir / "events.jsonl"
    out = []
    for line in f.read_text().splitlines() if f.exists() else []:
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def read_trades(state: Path) -> pd.DataFrame:
    f = state / "trades.csv"
    if not f.exists():
        return pd.DataFrame(columns=["sleeve", "symbol", "date", "entry_price", "qty", "net_usd", "fees_usd", "gross_usd", "matched_to"])
    t = pd.read_csv(f, dtype={"date": str})
    for c in ("entry_price", "qty", "net_usd", "fees_usd", "gross_usd"):
        t[c] = pd.to_numeric(t[c], errors="coerce")
    return t


def read_ledger(state: Path) -> pd.DataFrame:
    f = state / "analysis" / "signals.csv"
    return pd.read_csv(f, dtype={"date": str}) if f.exists() and f.stat().st_size > 5 else pd.DataFrame()


# --- 1. scorecard ---------------------------------------------------------------------
def sleeve_stats(t: pd.DataFrame, start: float) -> dict:
    if t.empty:
        return dict(trades=0, net_usd=0.0, fees_usd=0.0, avg_net_pct=None, win_pct=None, balance=start)
    r = t["net_usd"] / (t["entry_price"] * t["qty"])
    return dict(trades=len(t), net_usd=round(float(t["net_usd"].sum()), 2), fees_usd=round(float(t["fees_usd"].sum()), 2),
                avg_net_pct=round(float(r.mean()) * 100, 3), win_pct=round(float((t["net_usd"] > 0).mean()) * 100, 1),
                balance=round(start + float(t["net_usd"].sum()), 2))


def scorecard(day: str, trades: pd.DataFrame, events: list[dict], cfg_paper: dict) -> dict:
    out = {"sleeves": {}}
    for sl, c in cfg_paper["sleeves"].items():
        t = trades[trades["sleeve"] == sl]
        out["sleeves"][sl] = dict(all_time=sleeve_stats(t, c["start_balance_usd"]),
                                  today=sleeve_stats(t[t["date"] == day], c["start_balance_usd"]))
    # strategy against its matched random trade, pair by pair
    s, r = trades[trades["sleeve"] == "reclaim70"], trades[trades["sleeve"] == "random"]
    pairs = s.merge(r, left_on=["date", "symbol"], right_on=["date", "matched_to"], suffixes=("", "_rnd"))
    if len(pairs):
        diff = pairs["net_usd"] / (pairs["entry_price"] * pairs["qty"]) - pairs["net_usd_rnd"] / (pairs["entry_price_rnd"] * pairs["qty_rnd"])
        out["vs_random"] = dict(pairs=len(pairs), avg_edge_pct=round(float(diff.mean()) * 100, 3),
                                strategy_won=int((diff > 0).sum()),
                                verdict="too few pairs to judge (30 needed)" if len(pairs) < 30 else
                                ("ahead of random" if diff.mean() > 0 else "behind random"))
    else:
        out["vs_random"] = dict(pairs=0, avg_edge_pct=None, strategy_won=0, verdict="no matched pairs yet (30 needed to judge)")
    # plumbing
    kinds = Counter(e["kind"] for e in events)
    passes = sorted({e["bar"] for e in events if e["kind"] == "pass" and isinstance(e.get("bar"), int)})
    expected = set(range(0, 25))
    slips = [e["slippage_vs_limit_pct"] for e in events if e["kind"] == "entry" and e.get("slippage_vs_limit_pct") is not None]
    sig = [e for e in events if e["kind"] == "signal"]
    out["plumbing"] = dict(
        passes=len(passes), missed_bars=sorted(expected - set(passes)) if passes else [],
        signals=len(sig), bought=sum(e.get("decision") == "buy" for e in sig),
        skip_reasons=dict(Counter(_reason(e.get("why")) for e in sig if e.get("decision") == "skip")),
        problems={k: kinds[k] for k in PROBLEMS if kinds[k]},
        problem_reasons=dict(Counter(_reason(e.get("why") or e.get("note") or e.get("status")) for e in events if e["kind"] in PROBLEMS)),
        entries=kinds["entry"], avg_slippage_vs_limit_pct=round(float(np.mean(slips)), 3) if slips else None,
        errors=[(e.get("note") or "")[:200] for e in events if e["kind"] == "error"])
    return out


def go_live_gate(first_day: str, day: str, trades: pd.DataFrame, cfg: dict, cfg_paper: dict, history_weekly_pct: float | None = None) -> dict:
    """James's gate for real money: the sleeve's average weekly return after fees, against the 2-5% band.

    A week's return is its net profit over the sleeve's balance when the week began. Every week since
    paper trading started counts, including weeks with no trades (0%) and the week in progress.
    """
    g = cfg["go_live"]
    lo, hi = g["weekly_net_pct_min"], g["weekly_net_pct_max"]

    def weekly(sleeve: str) -> list[dict]:
        t = trades[trades["sleeve"] == sleeve]
        bal = float(cfg_paper["sleeves"][sleeve]["start_balance_usd"])
        wk = pd.to_datetime(t["date"]).dt.to_period("W-SUN") if len(t) else pd.Series(dtype=object)
        out = []
        for w in pd.period_range(pd.Timestamp(first_day), pd.Timestamp(day), freq="W-SUN"):
            net = float(t.loc[wk == w, "net_usd"].sum()) if len(t) else 0.0
            out.append(dict(week_of=str(w.start_time.date()), trades=int((wk == w).sum()) if len(t) else 0,
                            net_usd=round(net, 2), net_pct=round(net / bal * 100, 3)))
            bal += net
        return out

    weeks = weekly(g["sleeve"])
    avg = float(np.mean([w["net_pct"] for w in weeks]))
    rnd = weekly("random") if "random" in cfg_paper["sleeves"] else []
    bal = float(cfg_paper["sleeves"][g["sleeve"]]["start_balance_usd"]) + sum(w["net_usd"] for w in weeks)
    enough = len(weeks) >= g["min_weeks"]
    status = (f"too early to judge ({len(weeks)} of {g['min_weeks']} weeks)" if not enough else
              "below the target" if avg < lo else "inside the target band" if avg <= hi else "above the target band")
    return dict(sleeve=g["sleeve"], target_min_pct=lo, target_max_pct=hi, min_weeks=g["min_weeks"], weeks=len(weeks),
                avg_weekly_net_pct=round(avg, 3), this_week_net_pct=weeks[-1]["net_pct"], status=status,
                passed=bool(enough and avg >= lo), needed_usd_a_week=round(bal * lo / 100, 2),
                random_avg_weekly_net_pct=round(float(np.mean([w["net_pct"] for w in rnd])), 3) if rnd else None,
                history_weekly_pct=history_weekly_pct, by_week=weeks[-26:])


def history_weekly_pct(history: pd.DataFrame, cfg: dict, cfg_paper: dict, typical_cost: float) -> float | None:
    """What the current rule made a week in the 10-year test, on the sleeve's balance and trade size."""
    d = learn.combine(history, pd.DataFrame(), typical_cost)
    r = learn.select(d, cfg["current"])
    weeks = (d["date"].max() - d["date"].min()).days / 7
    if not len(r) or weeks <= 0:
        return None
    bal = cfg_paper["sleeves"][cfg["go_live"]["sleeve"]]["start_balance_usd"]
    return round(float(r.sum()) * cfg["trade_size_usd"] / bal / weeks * 100, 3)


def _reason(why: str | None) -> str:
    """Group reasons that differ only by their numbers (e.g. 'score 45.0 below 70')."""
    import re
    return re.sub(r"\$?-?\d+(\.\d+)?", "N", why or "unknown")


# --- 2. the day's signals --------------------------------------------------------------
def fetch_day(alp, day: str, symbols: list[str]) -> tuple[dict[str, pd.DataFrame], float | None]:
    """The day's 15-minute SIP bars per symbol (Yahoo-style tickers), and SPY's previous close."""
    d = pd.Timestamp(day)
    open_utc = (d + pd.Timedelta(minutes=570)).tz_localize(NY).tz_convert("UTC")
    close_utc = (d + pd.Timedelta(hours=16)).tz_localize(NY).tz_convert("UTC")
    now = pd.Timestamp.now(tz="UTC") - pd.Timedelta(minutes=16)          # the free plan holds back the last 15 minutes
    alp_syms = sorted({s.replace("-", ".") for s in symbols} | {"SPY"})
    b = alp.bars(alp_syms, "15Min", open_utc, min(close_utc, now) - pd.Timedelta(seconds=1), feed="sip")
    b["symbol"] = b["symbol"].str.replace(".", "-", regex=False)
    b["bar"] = ((b["t"] - open_utc) / pd.Timedelta(minutes=15)).astype(int)
    bars = {s: g.reset_index(drop=True) for s, g in b.groupby("symbol")}
    prev = alp.bars(["SPY"], "1Day", (d - pd.Timedelta(days=10)).tz_localize("UTC"), d.tz_localize("UTC") - pd.Timedelta(seconds=1), feed="sip")
    return bars, float(prev["c"].iloc[-1]) if len(prev) else None


def analyse_day(alp, state: Path, day: str, cfg: dict, cfg_paper: dict, rules: dict, trades: pd.DataFrame) -> pd.DataFrame | None:
    """Signal rows for one day, or None when it can't be done (no scores, or the bars are not all in yet)."""
    f = state / "days" / day / "scores.csv"
    if not f.exists():
        return None
    sc = pd.read_csv(f).set_index("symbol")
    sc["eligible"] = sc["eligible"].astype(str) == "True"
    bars, spy_prev = fetch_day(alp, day, sc.index[sc["eligible"]].tolist())
    if "SPY" not in bars or shadow.full_day(bars["SPY"]) is None:
        return None                                    # half day, holiday, or run before the bars were complete
    live = {}
    for e in read_events(state / "days" / day):
        if e["kind"] == "signal":
            live.setdefault(e["symbol"], e)
    return shadow.day_events(day, bars, sc, cfg, cfg_paper, rules["universe"]["excluded_symbols"], live, trades, spy_prev)


def ledger_summary(led: pd.DataFrame, day: str, min_score: float) -> dict:
    if led.empty:
        return dict(total=0, today=[], bands=[])
    r = led[led["rule"] == "reclaim"].copy()
    r["net"] = (r["r_ratchet"] - r["cost_pct"]) * 100
    r["rnd_net"] = (r["random_r_ratchet"] - r["cost_pct"]) * 100
    r["band"] = np.where(r["score"] >= min_score, f"{min_score:.0f}+", np.where(r["score"] >= 50, f"50-{min_score - 1:.0f}", "under 50"))
    bands = [dict(band=b, signals=len(g), avg_net_pct=round(float(g["net"].mean()), 3), win_pct=round(float((g["net"] > 0).mean()) * 100, 1),
                  random_avg_net_pct=round(float(g["rnd_net"].mean()), 3), edge_vs_random_pct=round(float((g["net"] - g["rnd_net"]).mean()), 3))
             for b, g in r.groupby("band")]
    t = r[r["date"] == day].sort_values("score", ascending=False)
    cols = ["symbol", "score", "live_score", "buy_bar", "drop_depth_pct", "rvol", "net", "rnd_net", "live_decision", "live_reason"]
    today = json.loads(t[[c for c in cols if c in t]].round(3).to_json(orient="records"))
    return dict(total=len(r), days=int(r["date"].nunique()), today=today, bands=bands,
                dip_signals=int((led["rule"] == "dip").sum()))


# --- report ---------------------------------------------------------------------------
def fmt(x, nd=2, plus=True) -> str:
    return "n/a" if x is None else f"{x:+.{nd}f}" if plus else f"{x:.{nd}f}"


def report(a: dict) -> str:
    s, L, led = a["scorecard"], a["learning"], a["ledger"]
    ch, wf, dr = L["challenger"], L["walk_forward"], L["drift"]
    out = [f"# Post-day analysis, {a['date']}", "", f"Written {a['written_uk']} UK.", ""]
    g = a["go_live"]
    out += [f"## Go-live gate: {g['target_min_pct']:g}-{g['target_max_pct']:g}% a week after fees", "",
            f"**{g['avg_weekly_net_pct']:+.2f}% a week on average over {g['weeks']} week(s). {g['status'].capitalize()}.** "
            f"This week so far {g['this_week_net_pct']:+.2f}%. The low end of the band needs about ${g['needed_usd_a_week']:.2f} a week on this balance. "
            f"Random benchmark: {fmt(g['random_avg_weekly_net_pct'])}% a week."
            + (f" For scale, the current rule made about {g['history_weekly_pct']:+.2f}% a week in the 10-year test." if g.get("history_weekly_pct") is not None else ""), "",
            "| Week starting | Trades | Net | Return |", "|---|---|---|---|"]
    out += [f"| {w['week_of']} | {w['trades']} | ${w['net_usd']:+.2f} | {w['net_pct']:+.2f}% |" for w in g["by_week"]]
    out += ["", "## Verdict", ""]
    out += [f"- {v}" for v in a["headlines"]]
    out += ["", "## Scorecard (real paper trades, IBKR Tiered fees taken off)", "",
            "| Sleeve | Balance | Today | Trades | All-time net | Avg per trade | Wins |", "|---|---|---|---|---|---|---|"]
    for sl, v in s["sleeves"].items():
        at, td = v["all_time"], v["today"]
        out.append(f"| {sl} | ${at['balance']:.2f} | ${td['net_usd']:+.2f} ({td['trades']}) | {at['trades']} | ${at['net_usd']:+.2f} | "
                   f"{fmt(at['avg_net_pct'])}% | {fmt(at['win_pct'], 0, False)}% |")
    vr = s["vs_random"]
    out += ["", f"Strategy against its matched random trades: {vr['pairs']} pairs, average edge {fmt(vr['avg_edge_pct'])} points. {vr['verdict'].capitalize()}.", ""]
    p = s["plumbing"]
    out += ["## Plumbing", "", f"- Passes run: {p['passes']} of 25" + (f"; missed bars {p['missed_bars']}" if p["missed_bars"] else ""),
            f"- Live signals seen by the bot: {p['signals']}, bought {p['bought']}"]
    out += [f"  - skipped, {k}: {v}" for k, v in p["skip_reasons"].items()]
    out += [f"- Problems: {p['problems'] or 'none'}"] + [f"  - {k}: {v}" for k, v in p["problem_reasons"].items()]
    if p["avg_slippage_vs_limit_pct"] is not None:
        out.append(f"- Average fill against the limit price: {p['avg_slippage_vs_limit_pct']:+.3f}%")
    if a.get("pipeline"):
        out += [""] + pipeline.report_lines(a["pipeline"])
    if a.get("news_lab"):
        from tradebot.newslab.run import report_lines as news_lines
        out += [""] + news_lines(a["news_lab"])
    if a.get("research"):
        out += [""] + research.report_lines(a["research"])
    if a.get("shadow_strategies"):
        out += [""] + feeds.shadow_report_lines(a["shadow_strategies"])
    if a.get("daily_review"):
        out += [""] + feeds.daily_report_lines(a["daily_review"])
    if a.get("switcher"):
        out += [""] + feeds.switcher_report_lines(a["switcher"])
    if a.get("news_tracker"):
        out += [""] + feeds.news_tracker_report_lines(a["news_tracker"])
    if a.get("research_signals"):
        out += [""] + feeds.signals_report_lines(a["research_signals"])
    if a.get("situations"):
        out += [""] + feeds.situation_report_lines(a["situations"])
    if a.get("fill_sim"):
        out += [""] + feeds.fill_sim_report_lines(a["fill_sim"])
    out += ["", f"## Signal ledger: {led['total']} reclaim signals recorded over {led.get('days', 0)} days", "",
            "Every reclaim at any score, replayed with the bot's exits and costs, next to a random stock bought at the same time.", ""]
    if led["today"]:
        out += ["| Today | Evening score | Live score | Buy bar | Deepest drop | Result after costs | Random stock | Bot did |", "|---|---|---|---|---|---|---|---|"]
        out += [f"| {r['symbol']} | {fmt(r.get('score'), 0, False)} | {fmt(r.get('live_score'), 0, False)} | {r['buy_bar']} | {fmt(r.get('drop_depth_pct'))}% | "
                f"{fmt(r.get('net'))}% | {fmt(r.get('rnd_net'))}% | {r.get('live_decision') or 'not seen'} {('(' + r['live_reason'] + ')') if r.get('live_reason') else ''} |"
                for r in led["today"]]
    else:
        out.append("No reclaim signals today.")
    if led["bands"]:
        out += ["", "| Score band (all days so far) | Signals | Avg after costs | Wins | Random | Edge over random |", "|---|---|---|---|---|---|"]
        out += [f"| {b['band']} | {b['signals']} | {fmt(b['avg_net_pct'])}% | {b['win_pct']:.0f}% | {fmt(b['random_avg_net_pct'])}% | {fmt(b['edge_vs_random_pct'])} pts |"
                for b in led["bands"]]
    out += ["", "## Learning loop", "", f"Data: {L['data']['history_signals']} history signals ({L['data']['first']} on) plus "
            f"{L['data']['live_shadow_signals']} live shadow signals. Current rule: {L['data']['current']}. Settings tried: {L['data']['grid_size']}.", "",
            f"**Is the live rule still behaving like its history?** {dr['status'].capitalize()}: {dr['note']}. "
            f"History {fmt(dr['history_net_pct'])}% a trade after costs over {dr['history_trades']} trades.", "",
            f"**Has re-tuning ever helped?** Picking the best setting each year from earlier years only made {fmt(wf['selector_net_pct'])}% a trade "
            f"({wf['selector_trades']} trades) against {fmt(wf['current_net_pct'])}% ({wf['current_trades']} trades) for simply keeping the current rule. "
            + ("Re-tuning helped." if wf["selector_beats_current"] else "Re-tuning did NOT help, so no change can be proposed."), "",
            "| Year | Setting picked from earlier years | Its trades | Its result | Current rule trades | Current rule result |", "|---|---|---|---|---|---|"]
    out += [f"| {y['year']} | {y['picked']} | {y['picked_trades']} | {fmt(y['picked_net_pct'])}% | {y['current_trades']} | {fmt(y['current_net_pct'])}% |" for y in wf["years"]]
    out += ["", f"**Best challenger** (found without looking at the last 24 months): {ch.get('challenger_name', 'none')}."]
    if "checks" in ch:
        out += [f"On the unseen months from {ch['holdout_from']}: challenger {fmt(ch['challenger_holdout']['net_pct'])}% over {ch['challenger_holdout']['trades']} trades, "
                f"current rule {fmt(ch['current_holdout']['net_pct'])}% over {ch['current_holdout']['trades']}.", "", "| Guard rail | Passed | Detail |", "|---|---|---|"]
        out += [f"| {c['check']} | {'yes' if c['passed'] else 'NO'} | {c['detail']} |" for c in ch["checks"]]
    out += ["", "**PROPOSAL awaiting James:** change the rule to " + ch["challenger_name"] + "." if ch.get("proposal")
            else "**No change proposed.** The rules stay as they are.", "", "**What lines up with results?** (90% range for the rank link; a range that crosses zero is no evidence)", "",
            "| Feature | Data | Signals | Link | Range | Reading |", "|---|---|---|---|---|---|"]
    out += [f"| {f['feature']} | {f['source']} | {f['n']} | {fmt(f.get('rho'), 3)} | {fmt(f.get('lo'), 3)} to {fmt(f.get('hi'), 3)} | {f['status']} |"
            for f in L["features"] if f["status"] != "too few"]
    few = [f for f in L["features"] if f["status"] == "too few"]
    if few:
        out += ["", f"Waiting for more live signals ({max(f['n'] for f in few)} so far, {a['min_features_n']} needed): " + ", ".join(f["feature"] for f in few) + "."]
    m = L["model"]
    out += ["", "**Small model on the logged features:** " + (
        f"tested on {m['months_tested']} unseen months. Its top third made {fmt(m['top_third_net_pct'])}% a trade against {fmt(m['all_net_pct'])}% for all signals. "
        + ("It helped; still report-only." if m["helps"] else "It did not help.") if m["status"] == "tested" else f"not trained yet ({m.get('note', m['status'])}).")]
    return "\n".join(out) + "\n"


def headlines(a: dict) -> list[str]:
    s, L, led = a["scorecard"], a["learning"], a["ledger"]
    g = a["go_live"]
    h = [f"GO-LIVE GATE ({g['target_min_pct']:g}-{g['target_max_pct']:g}% a week after fees): {g['avg_weekly_net_pct']:+.2f}% a week on average over {g['weeks']} week(s). {g['status'].capitalize()}."]
    if s["plumbing"]["errors"]:
        h.append(f"PLUMBING: {len(s['plumbing']['errors'])} error(s) today: {s['plumbing']['errors'][0]}")
    if s["plumbing"]["missed_bars"]:
        h.append(f"PLUMBING: {len(s['plumbing']['missed_bars'])} of 25 passes did not run")
    st, rn = s["sleeves"].get("reclaim70", {}).get("all_time"), s["sleeves"].get("random", {}).get("all_time")
    if st and rn:
        h.append(f"Paper trades so far: strategy {st['trades']} (${st['net_usd']:+.2f}), random benchmark {rn['trades']} (${rn['net_usd']:+.2f}). {s['vs_random']['verdict'].capitalize()}.")
    n_today = len(led["today"])
    h.append(f"Signal ledger: {n_today} reclaim signal(s) recorded today, {led['total']} in all.")
    h.append(f"Live vs history: {L['drift']['status']} ({L['drift']['note']}).")
    ch = L["challenger"]
    if ch.get("proposal"):
        h.append(f"PROPOSAL for your approval: {ch['challenger_name']}. Every guard rail passed. Nothing has been changed.")
    else:
        failed = [c["check"] for c in ch.get("checks", []) if not c["passed"]]
        h.append("No rule change proposed" + (f" (best challenger failed: {', '.join(failed)})." if failed else "."))
    return h


def update_proposals(state: Path, a: dict) -> list[dict]:
    f = state / "analysis" / "proposals.json"
    props = json.loads(f.read_text()) if f.exists() else []
    ch = a["learning"]["challenger"]
    if ch.get("proposal") and not any(p["change"] == ch["challenger"] and p["status"] == "awaiting James" for p in props):
        props.append(dict(id=f"P{len(props) + 1}", raised=a["date"], status="awaiting James", change=ch["challenger"],
                          summary=ch["challenger_name"], evidence=dict(holdout_from=ch["holdout_from"], challenger=ch["challenger_holdout"],
                                                                       current=ch["current_holdout"], checks=ch["checks"])))
    f.write_text(json.dumps(props, indent=1))
    return props


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default=str(ROOT / "data" / "paper"))
    ap.add_argument("--date", help="New York date; default: the latest day in the log")
    ap.add_argument("--no-fetch", action="store_true", help="skip Alpaca: scorecard and learning loop on what is already saved")
    a = ap.parse_args()
    state = Path(a.state)
    cfg = yaml.safe_load(open(ROOT / "config" / "analyst.yaml"))
    cfg_paper = yaml.safe_load(open(ROOT / "config" / "paper.yaml"))
    rules = load_rulebook()
    (state / "analysis").mkdir(parents=True, exist_ok=True)
    days = sorted(p.name for p in (state / "days").iterdir() if p.is_dir()) if (state / "days").exists() else []
    if not days:
        print("No paper log yet; nothing to analyse.")
        return 0
    day = a.date or days[-1]
    trades, led = read_trades(state), read_ledger(state)
    done = set(led["date"]) if len(led) else set()
    donef = state / "analysis" / "days_done.txt"
    done |= set(donef.read_text().split()) if donef.exists() else set()
    notes = []
    if not a.no_fetch:
        from tradebot.paper.alpaca import Alpaca
        alp = Alpaca()
        if alp.clock()["is_open"]:
            print("Market still open; the analysis runs after the close.")
            return 0
        for d in [x for x in days if x <= day and (x not in done or x == day)]:      # today, and any day missed earlier
            try:
                rows = analyse_day(alp, state, d, cfg, cfg_paper, rules, trades)
            except Exception as e:  # noqa: BLE001 - one bad day must not stop the report
                notes.append(f"{d}: signals not recorded ({type(e).__name__}: {e})")
                continue
            if rows is None:
                notes.append(f"{d}: signals not recorded (no scores, or the day's bars are not complete)")
                continue
            led = pd.concat([led[led["date"] != d] if len(led) else led, rows], ignore_index=True)
            done.add(d)
        led.to_csv(state / "analysis" / "signals.csv", index=False)
        donef.write_text("\n".join(sorted(done)) + "\n")
    history = pd.read_csv(ROOT / cfg["history_file"])
    typical = shadow.cost_pct(cfg["typical_price_usd"], cfg, cfg_paper)
    out = dict(date=day, written_uk=pd.Timestamp.now(tz="Europe/London").strftime("%d %b %Y %H:%M"),
               scorecard=scorecard(day, trades, read_events(state / "days" / day), cfg_paper),
               go_live=go_live_gate(days[0], day, trades, cfg, cfg_paper, history_weekly_pct(history, cfg, cfg_paper, typical)),
               ledger=ledger_summary(led, day, cfg["current"]["min_score"]),
               learning=learn.run(history, led, cfg, typical), notes=notes, min_features_n=cfg["monitor"]["min_features_n"])
    out["pipeline"] = pipeline.review(state, day, read_events(state / "days" / day), yaml.safe_load(open(ROOT / "config" / "squeeze.yaml")), cfg)
    nl = state / "analysis" / "news_lab.json"                            # written just before this by tradebot.newslab.run
    try:
        out["news_lab"] = json.loads(nl.read_text()) if nl.exists() else None
    except ValueError:
        out["news_lab"] = None
    out["research"] = research.review(state)                            # the nightly research loop (research/autolab)
    out["shadow_strategies"] = feeds.shadow_review(state)               # research near misses on live data (pipeline/shadow.py)
    out["daily_review"] = feeds.daily_review(state)                     # weekly patterns loop (daily_review/ on the paper log)
    out["switcher"] = feeds.switcher_review(state)                      # strategy switcher forward test (pipeline/switcher.py)
    out["news_tracker"] = feeds.news_tracker_review(state)              # news-type tracker (tradebot.newslab.tracker)
    out["research_signals"] = feeds.signals_review(state)               # research loop's signals of the day (autolab/signals/)
    out["fill_sim"] = feeds.fill_sim_review(state)                      # fills replayed on the recorder's bid/ask (tradebot.fillsim)
    out["situations"] = feeds.situation_review(state)                   # shared situation labels and book caps (records only)
    out["headlines"] = (headlines(out) + [f"PIPELINE: {x}" for x in out["pipeline"]["suggestions"]]
                        + research.headlines(out["research"]) + feeds.shadow_headlines(out["shadow_strategies"]) + feeds.switcher_headlines(out["switcher"])
                        + feeds.daily_headlines(out["daily_review"]) + feeds.news_tracker_headlines(out["news_tracker"])
                        + feeds.signals_headlines(out["research_signals"])
                        + feeds.situation_headlines(out["situations"]) + notes)
    out["proposals"] = update_proposals(state, out)
    text = report(out)
    (state / "analysis" / "latest.json").write_text(json.dumps(out, indent=1, default=str))
    (state / "analysis" / "report.md").write_text(text)
    (state / "days" / day / "analysis.md").write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
