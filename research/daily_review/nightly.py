"""Nightly strategy review (Mon-Fri 11:50 PM UK): the research loop's ideas applied to that day's real data + news.

    python research/daily_review/nightly.py                  # last finished session
    python research/daily_review/nightly.py --date 2026-12-04

For every idea in the research loop's ledger (near misses first) it uses the settings walk-forward
picked last and reports, for the session:
  - NEW signals (entry would be the next open), with the news the crawler and Alpaca had on the stock,
    a catalyst tag, the movers-study driver label if any, and for shorts Alpaca's borrow status,
  - trades that CLOSED today (net after IBKR Tiered fees, slippage, borrow) and whether news explains them,
  - open trades marked at today's close,
  - live vs backtest drift per idea since it entered the ledger.
Rows accumulate in project files daily-review/ledger/signals.jsonl (one row per idea, stock, signal day),
so win rates by catalyst tag build up over time. Records only: nothing is sent to Alpaca or IBKR.
Reuses the research loop's own signal and trade code (research/autolab), so the rules are identical.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess

import numpy as np
import pandas as pd

import common as C

LOOK_DAYS = 45          # calendar days of signals to keep re-marking (covers 20-day holds)
LEDGER = C.OUT / "ledger" / "signals.jsonl"
AUTOLAB_LEDGER = C.PF / "autolab" / "ledger"
# Shared signals-of-the-day file the research loop publishes once per panel date (agreed 11 Dec 2026 after the
# tape/research audit). When it exists the nightly reads it instead of re-running ~180 ideas' signal code and
# only adds its own columns (news tags, borrow, drift). One JSON row per idea, stock and signal day with at
# least: family, tier, sym, side, signal_date, price, status (new signal / open / closed today / closed),
# net, days, entry_date. Missing file = compute here as before.
SHARED_SIGNALS = C.PF / "autolab" / "signals"
PROVISIONAL = ("Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since "
               "late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is "
               "fixing both (audit, 11 Dec 2026).")


def _ideas():
    """(family, tier) -> settings, from the research loop's ledger (mirror in project files)."""
    from families import BY_NAME
    todo = {}
    for line in (AUTOLAB_LEDGER / "ideas.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["family"] in BY_NAME and r.get("picks"):
            p = r["picks"][max(r["picks"], key=int)]
            todo[(r["family"], r["tier"])] = {"family": r["family"], "tier": r["tier"], "params": p,
                                              "since": r["date"], "backtest_net": r.get("oos_net"),
                                              "verdict": r["verdict"], "near_miss": False}
    sh = AUTOLAB_LEDGER / "shadow.json"
    if sh.exists():
        for s in json.loads(sh.read_text()):
            k = (s["family"], s["tier"])
            todo[k] = {**todo.get(k, {}), "family": s["family"], "tier": s["tier"], "params": s["params"],
                       "since": s["since"], "near_miss": True, "why": s.get("why", "")}
            todo[k].setdefault("backtest_net", None)
    return todo, BY_NAME


def _no_borrow(b) -> bool:
    """True only when the research loop recorded that IBKR could not lend the stock on the entry day."""
    return isinstance(b, (bool, np.bool_)) and not bool(b)


def _shared_rows(day: dt.date, todo: dict):
    """Rows from the research loop's signals-of-the-day file, or None when it is missing for this day."""
    f = SHARED_SIGNALS / f"{day}.jsonl"
    if not f.exists():
        return None
    rows = []
    for line in f.read_text().splitlines():
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        k = (r.get("family"), r.get("tier"))
        if k not in todo or not r.get("sym") or r["sym"] in C.NEVER:
            continue
        # live only, as in the computed path: signals before the idea entered the ledger were its backtest
        if str(r.get("signal_date", ""))[:10] < str(todo[k].get("since", ""))[:10]:
            continue
        rows.append({"family": k[0], "tier": k[1], "near_miss": bool(todo[k].get("near_miss")),
                     "side": int(r.get("side", 0)), "signal_date": str(r["signal_date"])[:10], "sym": r["sym"],
                     "price": r.get("price"), "params": json.dumps(r.get("params", todo[k]["params"])),
                     "status": r.get("status"), "net": r.get("net"), "days": r.get("days", 0),
                     "entry_date": r.get("entry_date"),
                     # research loop marks new signals built before FINRA short volume for the day was in
                     "provisional": r.get("provisional"),
                     # research loop: was the short on IBKR's shortable list on the entry day (null = unknown)
                     "borrowable_at_entry": r.get("borrowable_at_entry")})
    print(f"read {len(rows)} rows from {f}", flush=True)
    return rows


def _movers(day: dt.date) -> dict:
    p = C.PF / "movers-research" / "movers_ledger.jsonl"
    out = {}
    if p.exists():
        for line in p.read_text().splitlines():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r.get("date") == str(day):
                out[r["sym"]] = r.get("driver")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default="")
    ap.add_argument("--no-publish", action="store_true")
    a = ap.parse_args()
    day = dt.date.fromisoformat(a.date) if a.date else C.last_finished_session()

    panel = C.load_panel(top_up=True)
    mkt = C.market(panel)
    if pd.Timestamp(day) not in mkt.dates:
        print(f"{day} is not in the price panel (holiday or data not ready); nothing to do")
        return
    T = mkt.idx(day)                            # index of the review day
    # cut the panel at the review day so a re-run for an old date sees only what was known then
    if T < mkt.T - 1:
        panel = {k: v.iloc[:T + 1] for k, v in panel.items()}
        mkt = C.market(panel)
    from engine import events, simulate
    todo, BY_NAME = _ideas()
    lo = pd.Timestamp(day) - pd.Timedelta(days=LOOK_DAYS)

    rows, skipped = [], []
    shared = _shared_rows(day, todo)
    if shared is not None:
        # the shared file can lack signals dated the review day itself (engine.events drops the panel's last
        # day), so near misses still get today's new signals computed here; other ideas rely on the file
        rows = shared
        have_new = any(r["status"] == "new signal" for r in shared)
        todo_loop = {} if have_new else {k: v for k, v in todo.items() if v.get("near_miss")}
    else:
        todo_loop = todo
    for s in todo_loop.values():
        fam = BY_NAME[s["family"]]
        if getattr(fam, "trades", None):
            skipped.append(s["family"])          # intraday families need 5-min data; scored by the loop itself
            continue
        p, tier = s["params"], s["tier"]
        rule = fam.rule(tier, p)
        # live only: signals from the day the idea entered the ledger (earlier days were its backtest)
        start = max(lo, pd.Timestamp(s["since"]))
        try:
            sig = fam.sig(mkt, tier, p)
            # engine.events() drops signals on the panel's last day (its entry day is not in the data yet),
            # so take earlier days from events() and today's signals straight from the signal array
            ti, ni = events(mkt, sig, rule.hold, lo=start, hi=pd.Timestamp(day) + pd.Timedelta(days=1))
        except Exception as e:
            skipped.append(f"{s['family']} ({e.__class__.__name__})")
            continue
        busy = {n for t, n in zip(ti, ni) if t + rule.hold >= mkt.T - 1}   # still holding: one trade per stock
        if pd.Timestamp(day) >= start:
            for n in np.nonzero(np.asarray(sig[mkt.T - 1], dtype=bool))[0]:
                if n not in busy:
                    rows.append({**_base(s, fam, mkt, mkt.T - 1, n), "status": "new signal", "net": None, "days": 0})
        old = np.ones(len(ti), dtype=bool)
        if shared is None and old.any():
            tr = simulate(mkt, ti[old], ni[old], rule)
            for r in tr.itertuples():
                rows.append({**_base(s, fam, mkt, r.ti, r.ni), "status": _status(mkt, rule, r),
                             "net": float(r.net), "days": int(r.days), "entry_date": str(r.entry_date.date())})
    df = pd.DataFrame(rows)

    # ------------- news context for every signal day (prev close -> 8 PM NY of the signal day)
    print("signals done:", len(df), "rows", flush=True)
    C.fetch_paper_log()
    if len(df):
        sig_days = sorted(set(df["signal_date"]))
        d0 = mkt.dates[mkt.idx(sig_days[0]) - 1].date()
        a_ = dt.datetime.combine(d0, dt.time(16, 0), C.NY).astimezone(dt.timezone.utc)
        b_ = dt.datetime.combine(day, dt.time(20, 0), C.NY).astimezone(dt.timezone.utc)
        cdays = [d0 + dt.timedelta(days=i) for i in range((day - d0).days + 2)]
        focus = df["near_miss"] | df["status"].isin(["new signal", "closed today"])
        news = C.news_index(a_, b_, cdays, sorted(set(df.loc[focus, "sym"])))
        prev = {str(mkt.dates[i].date()): mkt.dates[i - 1].date() for i in range(1, mkt.T)}
        tags, heads, crawl = [], [], []
        for r in df.itertuples():
            sd = dt.date.fromisoformat(r.signal_date)
            w0 = dt.datetime.combine(prev[r.signal_date], dt.time(16, 0), C.NY).astimezone(dt.timezone.utc)
            w1 = dt.datetime.combine(sd, dt.time(20, 0), C.NY).astimezone(dt.timezone.utc)
            g = news[(news["sym"] == r.sym) & (news["t"] >= w0) & (news["t"] < w1)] if len(news) else news
            tg = C.best_tag(g["tag"]) if len(g) else "no news"
            tags.append(tg)
            gg = g[g["tag"] == tg] if len(g) else g
            heads.append(gg["title"].iloc[0][:100] if len(gg) else "")
            crawl.append(bool(len(g) and g["src"].str.startswith("crawler").any()))
        df["news_tag"], df["headline"], df["crawler_had_it"] = tags, heads, crawl
        mv = _movers(day)
        df["movers_driver"] = [mv.get(s) if d == str(day) else None for s, d in zip(df["sym"], df["signal_date"])]
        # borrow status for new short signals (the shorts' biggest unknown)
        bor = {}
        for r in df[(df["status"] == "new signal") & (df["side"] < 0) & df["near_miss"]].itertuples():
            if r.sym not in bor:
                bor[r.sym] = C.borrow(r.sym)
        # IBKR's own borrow list (fee % a year, shares available), saved nightly by the pipeline
        ib = {}
        txt_ = C.paper_log_show("shadow/switch_borrow.json")
        if txt_ is not None:
            try:
                ib = json.loads(txt_).get("ibkr") or {}
            except json.JSONDecodeError:
                ib = {}
        short_new = (df["status"] == "new signal") & (df["side"] < 0)
        def _ib(s_, i):
            v = ib.get(s_)
            return v[i] if isinstance(v, (list, tuple)) and len(v) > i else None
        df["ibkr_fee_pct"] = [_ib(s, 0) if sn else None for s, sn in zip(df["sym"], short_new)]
        df["ibkr_shares"] = [_ib(s, 1) if sn else None for s, sn in zip(df["sym"], short_new)]
        df["borrow"] = [bor.get(s, {}).get("borrow_status") if st == "new signal" and sd_ < 0 else None
                        for s, st, sd_ in zip(df["sym"], df["status"], df["side"])]
        df["easy_to_borrow"] = [bor.get(s, {}).get("easy_to_borrow") if st == "new signal" and sd_ < 0 else None
                                for s, st, sd_ in zip(df["sym"], df["status"], df["side"])]

    # ------------- ledger upsert (keeps borrow/news as first recorded on the signal night)
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    led = {}
    if LEDGER.exists():
        for line in LEDGER.read_text().splitlines():
            r = json.loads(line)
            led[(r["family"], r["tier"], r["sym"], r["signal_date"])] = r
    for r in df.to_dict("records") if len(df) else []:
        k = (r["family"], r["tier"], r["sym"], r["signal_date"])
        old = led.get(k, {})
        keep = {f: old[f] for f in ("borrow", "easy_to_borrow", "ibkr_fee_pct", "ibkr_shares", "first_seen")
                if old.get(f) is not None}
        led[k] = {**r, **keep, "first_seen": old.get("first_seen", str(day)), "updated": str(day)}
    with open(LEDGER, "w") as f:
        for r in led.values():
            f.write(json.dumps(r, default=str) + "\n")
    L = pd.DataFrame(list(led.values()))

    # ------------- report
    rep = C.OUT / "nightly"
    rep.mkdir(parents=True, exist_ok=True)

    def idx_ret(sym):
        if sym not in mkt.cols:
            return np.nan
        n = int(np.where(mkt.cols == sym)[0][0])
        return mkt.c[-1, n] / mkt.c[-2, n] - 1
    mood = " | ".join(f"{s} {C.pct(idx_ret(s), 1)}" for s in ("SPY", "QQQ", "IWM", "VIXY"))
    out = [f"# Nightly strategy review: {day}", "",
           "The research loop's ideas applied to today's real prices and news. Records only, no orders. "
           "Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. "
           "* = near miss being watched.", "", f"_{PROVISIONAL}_", "",
           "Signals: " + ("research loop's shared signals-of-the-day file." if shared is not None
                          else "computed here from the research loop's code (shared file not published yet)."),
           "", f"Market: {mood}", ""]

    def table(sub, cols, title):
        nonlocal out
        out += [f"## {title} ({len(sub)})", ""]
        if not len(sub):
            out += ["None.", ""]
            return
        sub = sub.copy()
        sub["idea"] = (sub["family"] + sub["near_miss"].map({True: " *", False: ""}) + " (" + sub["tier"] + ")"
                       + (sub["idea_note"] if "idea_note" in sub else ""))
        if "net" in sub:
            sub["net"] = sub["net"].map(lambda x: C.pct(x, 1) if x is not None and np.isfinite(x) else "")
        out += [C.to_md(sub[cols], index=False), ""]

    if len(df):
        df = df.sort_values(["near_miss", "family"], ascending=[False, True])
        if "provisional" not in df:
            df["provisional"] = None
        # mark provisional signals (FINRA short volume for the day not in yet); real only if open next night
        if "borrowable_at_entry" not in df:
            df["borrowable_at_entry"] = None
        df["idea_note"] = [(" (provisional)" if isinstance(v, str) and v.strip() and st == "new signal" else "")
                           + (" (could not be traded: no IBKR borrow at entry)" if _no_borrow(b) else "")
                           for v, st, b in zip(df["provisional"], df["status"], df["borrowable_at_entry"])]
        nm = df[df["near_miss"]]
        out += ["# Near misses (the ideas closest to passing)", ""]
        table(nm[nm["status"] == "new signal"], ["idea", "sym", "side", "price", "news_tag", "headline", "movers_driver",
                                                 "borrow", "ibkr_fee_pct", "ibkr_shares"],
              "New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year)")
        table(nm[nm["status"] == "closed today"], ["idea", "sym", "signal_date", "days", "net", "news_tag", "headline"],
              "Trades that closed today")
        table(nm[nm["status"] == "open"], ["idea", "sym", "signal_date", "days", "net", "news_tag"],
              "Open trades, marked at today's close")
        rest = df[~df["near_miss"]]
        if len(rest):
            g = rest.groupby(["family", "tier"])
            summ = pd.DataFrame({
                "new signals": g["status"].apply(lambda x: int((x == "new signal").sum())),
                "closed today": g["status"].apply(lambda x: int((x == "closed today").sum())),
                "closed today net": g.apply(lambda x: x.loc[x["status"] == "closed today", "net"].mean()),
                "open": g["status"].apply(lambda x: int((x == "open").sum())),
                "open mark": g.apply(lambda x: x.loc[x["status"] == "open", "net"].mean()),
            })
            for c_ in ("closed today net", "open mark"):
                summ[c_] = summ[c_].map(lambda x: C.pct(x, 1) if np.isfinite(x) else "")
            out += ["# Other ideas (failed the gates; watched in case they start working)", "",
                    C.to_md(summ[(summ["new signals"] + summ["closed today"] + summ["open"]) > 0]), ""]
            ns = rest[rest["status"] == "new signal"].head(25)
            if len(ns):
                ns = ns.assign(idea=ns["family"] + " (" + ns["tier"] + ")")
                out += ["Their new signals today:", "",
                        C.to_md(ns[["idea", "sym", "side", "price", "news_tag", "headline", "movers_driver"]], index=False), ""]
            ct = rest[rest["status"] == "closed today"]
            if len(ct):
                bt = ct.groupby("news_tag")["net"].agg(["size", "mean"])
                bt.columns = ["trades", "net/trade"]
                bt["net/trade"] = bt["net/trade"].map(lambda x: C.pct(x, 1))
                out += ["Other ideas' trades closed today, by catalyst on the signal day:", "", C.to_md(bt), ""]
    else:
        out += ["No signals or open trades in the last few weeks for any idea.", ""]

    closed = L[L["status"].isin(["closed", "closed today"])] if len(L) else L
    # shorts that IBKR could not lend on the entry day could not have been traded: keep them out of live results
    n_nb = 0
    if len(closed) and "borrowable_at_entry" in closed:
        nb = closed["borrowable_at_entry"].map(_no_borrow)
        n_nb = int(nb.sum())
        closed = closed[~nb]
    if len(closed):
        g = closed.groupby(["family", "tier"])
        drift = pd.DataFrame({"live trades": g.size(), "live net/trade": g["net"].mean(),
                              "live win rate": g["net"].apply(lambda s: (s > 0).mean())})
        bt = {(s["family"], s["tier"]): s.get("backtest_net") for s in todo.values()}
        drift["backtest net/trade"] = [bt.get(k) for k in drift.index]
        drift["gap vs backtest"] = drift["live net/trade"] - drift["backtest net/trade"].astype(float)
        for c_ in ("live net/trade", "live win rate", "backtest net/trade", "gap vs backtest"):
            drift[c_] = drift[c_].map(lambda x: C.pct(x, 1) if x is not None and np.isfinite(x) else "")
        out += ["## Live vs backtest drift (all closed review trades so far)", "",
                f"Excludes {n_nb} closed short(s) with no IBKR borrow on the entry day." if n_nb else "",
                C.to_md(drift), ""]
        bytag = closed.groupby("news_tag")["net"].agg(["size", "mean", lambda s: (s > 0).mean()])
        bytag.columns = ["trades", "net/trade", "win rate"]
        bytag["net/trade"] = bytag["net/trade"].map(lambda x: C.pct(x, 1))
        bytag["win rate"] = bytag["win rate"].map(lambda x: f"{x:.0%}")
        out += ["## Does the news explain it? Closed trades by catalyst on the signal day", "", C.to_md(bytag), ""]
    # W2026-12-18-2 / research B155 (forward-only): would a contract/deal press-release veto help mover longs?
    vf = ["follow_through_long", "gap_hold_long", "catalyst_8k_long"]
    vc = closed[closed["family"].isin(vf)] if len(closed) else closed
    if len(vc) and "news_tag" in vc:
        veto = vc["news_tag"].isin(["contract/deal"])
        vt = pd.DataFrame({k: {"trades": int(m.sum()),
                               "net/trade": C.pct(vc.loc[m, "net"].mean(), 1) if m.any() else "",
                               "win rate": f"{(vc.loc[m, 'net'] > 0).mean():.0%}" if m.any() else ""}
                           for k, m in (("vetoed (contract/deal)", veto), ("kept", ~veto))}).T
        out += ["## Contract/deal veto check (W2026-12-18-2, forward-only, research B155)",
                "Closed live trades of the mover longs (" + ", ".join(vf) + "), split by the signal day's news tag.",
                "", C.to_md(vt), ""]
    if skipped:
        out += [f"Not scored here (intraday ideas, scored by the loop's own forward log): {', '.join(sorted(set(skipped)))}", ""]
    out += ["Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), "
            "Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.", ""]
    md = rep / f"{day}.md"
    md.write_text("\n".join(out) + "\n")
    summary = {
        "date": str(day), "new_signals": int((df["status"] == "new signal").sum()) if len(df) else 0,
        "closed_today": int((df["status"] == "closed today").sum()) if len(df) else 0,
        "open": int((df["status"] == "open").sum()) if len(df) else 0,
        "near_miss_signals": df[(df["status"] == "new signal") & df["near_miss"]][["family", "tier", "sym", "borrow",
                                                                              "ibkr_fee_pct", "ibkr_shares",
                                                                              "provisional"]]
        .to_dict("records") if len(df) else [],
        "live_closed_trades_total": int(len(closed)),
        "provisional": True, "signals_source": "shared" if shared is not None else "computed",
    }
    js = rep / "latest.json"
    js.write_text(json.dumps(summary, indent=1, default=str))
    (rep / "latest.md").write_text(md.read_text())
    print(md)
    if not a.no_publish:
        from review_publish import publish
        publish({"nightly/latest.md": md, "nightly/latest.json": js, "ledger/signals.jsonl": LEDGER},
                f"Nightly strategy review {day}")


def _status(mkt, rule, r) -> str:
    """closed today / closed / open. A trade whose full hold has not passed is open unless its stop or target hit."""
    last = mkt.T - 1
    if r.ti + rule.hold <= last:
        return "closed today" if r.ti + r.days == last else "closed"
    ei = r.ti + 1
    entry = mkt.o[ei, r.ni]
    s = rule.side
    for k in range(ei, last + 1):
        hit = False
        if rule.stop:
            adv = mkt.l[k, r.ni] if s > 0 else mkt.h[k, r.ni]
            hit |= (adv <= entry * (1 - rule.stop)) if s > 0 else (adv >= entry * (1 + rule.stop))
        if rule.target:
            fav = mkt.h[k, r.ni] if s > 0 else mkt.l[k, r.ni]
            hit |= (fav >= entry * (1 + rule.target)) if s > 0 else (fav <= entry * (1 - rule.target))
        if hit:
            return "closed today" if k == last else "closed"
    return "open"


def _base(s, fam, mkt, t, n):
    return {"family": s["family"], "tier": s["tier"], "near_miss": bool(s.get("near_miss")), "side": int(fam.side),
            "signal_date": str(mkt.dates[t].date()), "sym": str(mkt.cols[n]),
            "price": round(float(mkt.rc[t, n]), 2) if np.isfinite(mkt.rc[t, n]) else None,
            "params": json.dumps(s["params"])}


if __name__ == "__main__":
    main()
