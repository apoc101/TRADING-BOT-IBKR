"""Weekly pattern study (Saturdays 5 PM UK): price rises vs news/catalysts vs volume and extended-hours volume.

    python research/daily_review/weekly.py                 # the last finished week
    python research/daily_review/weekly.py --friday 2026-12-04

For every stock that moved 10%+ in a day during the week ($1+, $1m+ traded that day, funds and TJX
excluded) it records: the catalyst (crawler feed + Alpaca news, tagged by type), when the news landed
vs when the price started moving (5-minute bars), gap vs intraday shape, relative volume, after-hours +
pre-market volume, share count, and what happened next (next-day open-to-close and close-to-close, and
drift to Friday). Then it sets the week against the same price/volume buckets in 2020-2026 history, so a
pattern that is only this week's noise shows up as such.

A weekly pattern is NOT evidence. Hypotheses go to the research loop's inbox
(project files daily-review/autolab_inbox.jsonl) and must pass the loop's gates.
Records only, no orders.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from collections import Counter

import numpy as np
import pandas as pd

import common as C

MOVE = 0.10
SLIP = 0.0015          # per side, small-cap level (most movers are small)


def _f(x):
    return None if x is None or not np.isfinite(x) else float(x)


def move_start_times(rows: pd.DataFrame) -> dict:
    """First 5-minute bar (04:00-16:00 NY) whose high is 5%+ above the previous close, per (sym, day)."""
    out = {}
    for day, g in rows.groupby("date"):
        d = pd.Timestamp(day).date()
        a = dt.datetime.combine(d, dt.time(4, 0), C.NY).astimezone(dt.timezone.utc)
        b = dt.datetime.combine(d, dt.time(16, 0), C.NY).astimezone(dt.timezone.utc)
        syms = sorted(set(g["sym"]))
        pc = dict(zip(g["sym"], g["prev_rclose"]))
        for i in range(0, len(syms), 100):
            chunk, tok = syms[i:i + 100], None
            while True:
                p = {"symbols": ",".join(chunk), "timeframe": "5Min", "start": a.strftime("%Y-%m-%dT%H:%M:%SZ"),
                     "end": b.strftime("%Y-%m-%dT%H:%M:%SZ"), "adjustment": "raw", "feed": "sip", "limit": 10000}
                if tok:
                    p["page_token"] = tok
                r = C.get("https://data.alpaca.markets/v2/stocks/bars", p)
                for s, bars in (r.get("bars") or {}).items():
                    if (s, d) in out or not pc.get(s):
                        continue
                    for bar in bars:
                        if bar["h"] >= pc[s] * 1.05:
                            out[(s, d)] = pd.Timestamp(bar["t"])
                            break
                tok = r.get("next_page_token")
                if not tok:
                    break
    return out


def tracker_history(week_tags: set) -> list[str]:
    """Longer history per catalyst type from the pipeline's news tracker (paper-log analysis/news_tracker.json)."""
    txt = C.paper_log_show("analysis/news_tracker.json")
    if txt is None:
        return []
    try:
        tr = json.loads(txt)
    except json.JSONDecodeError:
        return []
    rows = []
    for t in tr.get("types") or []:
        base = str(t.get("tag", "")).replace(" up", "").replace(" down", "")
        if base in week_tags or t.get("tag") in week_tags:
            rows.append({"news type": t.get("tag"), "events": t.get("events"),
                         "day move vs SPY %": t.get("x_day_mean"), "next day vs SPY %": t.get("x_d1_mean"),
                         "5 days vs SPY %": t.get("x_d5_mean"), "next day up share": t.get("d1_up_share")})
    if not rows:
        return []
    return ["## The same catalyst types in the news tracker (all stored history)", "",
            f"From the pipeline's news tracker, as of {tr.get('as_of')}, {tr.get('events')} events since "
            f"{tr.get('since')}. Mean move in excess of SPY. Use it to judge whether this week's catalyst results "
            "are normal for the type.", "", C.to_md(pd.DataFrame(rows), index=False), ""]


def earlier_weeks(fri, up, idx, breadth) -> list[str]:
    """Week-on-week tables: this week next to every earlier weekly study, plus all weeks pooled by catalyst."""
    prev = []
    for d in sorted((C.OUT / "weekly").glob("20*")):
        if d.name < str(fri) and (d / "up_movers.csv").exists():
            u = pd.read_csv(d / "up_movers.csv")
            sm = json.loads((d / "summary.json").read_text()) if (d / "summary.json").exists() else {}
            prev.append((d.name, u, sm))
    L = ["## Compared with earlier weeks", ""]
    if not prev:
        return L + ["This is the first weekly study, so there is nothing to compare yet.", ""]

    def row(name, u, spy, br):
        t = lambda tag: u.loc[u["tag"] == tag, "nxt_o2c_net"].mean()
        return {"week ending": name, "SPY": C.pct(spy, 1), "breadth": f"{br:.0%}" if br is not None else "",
                "up-movers": len(u), "next day long net": C.pct(u["nxt_o2c_net"].mean(), 1),
                "no news": C.pct(t("no news"), 1), "fda/clinical": C.pct(t("fda/clinical"), 1),
                "contract/deal": C.pct(t("contract/deal"), 1), "earnings": C.pct(t("earnings"), 1),
                "offering": C.pct(t("offering"), 1),
                "ext vol 50%+": C.pct(u.loc[u["ext_b"] == "50%+", "nxt_o2c_net"].mean(), 1),
                "no-news share": f"{(u['tag'] == 'no news').mean():.0%}"}
    rows = [row(n, u, (sm.get("index_returns") or {}).get("SPY"), sm.get("breadth")) for n, u, sm in prev]
    rows.append(row(str(fri), up, idx.get("SPY"), breadth))
    L += ["Next-day long net (buy next open, sell next close) for 10%+ up-movers, by week and catalyst:", "",
          C.to_md(pd.DataFrame(rows), index=False), ""]
    pooled = pd.concat([u for _, u, _ in prev] + [up], ignore_index=True)
    g = pooled.groupby("tag")
    weeks_pos = pd.concat([u.assign(wk=n) for n, u, _ in prev] + [up.assign(wk=str(fri))]) \
        .groupby(["tag", "wk"])["nxt_o2c_net"].mean().unstack()
    t = pd.DataFrame({"trades with next day": g["nxt_o2c_net"].count(), "next day long net": g["nxt_o2c_net"].mean(),
                      "win rate": g["nxt_o2c_net"].apply(lambda x: (x.dropna() > 0).mean()),
                      "weeks positive": (weeks_pos > 0).sum(axis=1).astype(str) + " of " + weeks_pos.notna().sum(axis=1).astype(str)})
    t = t.sort_values("trades with next day", ascending=False)
    t["next day long net"] = t["next day long net"].map(lambda x: C.pct(x, 1))
    t["win rate"] = t["win rate"].map(lambda x: "" if not np.isfinite(x) else f"{x:.0%}")
    L += [f"All {len(prev) + 1} weeks pooled, by catalyst (a pattern that repeats across weeks is worth more "
          "than one strong week):", "", C.to_md(t), ""]
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--friday", default="")
    ap.add_argument("--no-intraday", action="store_true", help="skip the 5-minute move-start download")
    a = ap.parse_args()
    fri = dt.date.fromisoformat(a.friday) if a.friday else C.last_finished_session()
    fri += dt.timedelta(days=(4 - fri.weekday()) % 7 - (7 if fri.weekday() > 4 else 0))
    mon = fri - dt.timedelta(days=4)

    panel = C.load_panel(top_up=True)
    mkt = C.market(panel)
    D = mkt.dates
    wk = np.where((D >= pd.Timestamp(mon)) & (D <= pd.Timestamp(fri)))[0]
    assert len(wk), f"no sessions between {mon} and {fri} in the panel"
    fri_i = wk[-1]
    o, h, l, c, v, rc = mkt.o, mkt.h, mkt.l, mkt.c, mkt.v, mkt.rc
    pc = np.vstack([np.full((1, mkt.N), np.nan), c[:-1]])
    prc = np.vstack([np.full((1, mkt.N), np.nan), rc[:-1]])
    ret, gap, intra = c / pc - 1, o / pc - 1, c / o - 1
    vmed = pd.DataFrame(v).rolling(20, min_periods=10).median().shift(1).to_numpy()
    rvol = v / vmed
    dvol = rc * v * (c / np.where(rc > 0, rc, np.nan)) ** 0   # raw $ traded
    dvol = rc * v / np.where(c > 0, c / np.where(rc > 0, rc, np.nan), np.nan)
    clv = (c - l) / (h - l)
    nxt_o2c = np.vstack([o[1:] / o[1:] * 0 + (c[1:] / o[1:] - 1), np.full((1, mkt.N), np.nan)])
    nxt_c2c = np.vstack([c[1:] / c[:-1] - 1, np.full((1, mkt.N), np.nan)])
    nxt_gap = np.vstack([o[1:] / c[:-1] - 1, np.full((1, mkt.N), np.nan)])
    from engine import fees_pct
    cost = fees_pct(np.where(rc > 0, rc, 1.0)) + 2 * SLIP
    ok = mkt.stock & (rc >= 1.0) & (dvol >= 1e6)
    ok &= ~np.isin(mkt.cols, list(C.NEVER) + sorted(C.non_common()))[None, :]

    # extended hours (raw volumes; ah_vol on day t = the evening before)
    ext = C.ext_panel()
    ext_ratio = np.full_like(c, np.nan)
    pm_gap = np.full_like(c, np.nan)
    if ext is not None:
        cols = [s for s in mkt.cols if s in ext["ah_vol"].columns]
        ah = ext["ah_vol"].reindex(index=D, columns=mkt.cols).to_numpy("float64")
        pm = ext["pm_vol"].reindex(index=D, columns=mkt.cols).to_numpy("float64")
        pmpx = ext["pm_px"].reindex(index=D, columns=mkt.cols).to_numpy("float64")
        # raw volume median (the panel volume is split-adjusted; convert with rc/c)
        k = np.where(c > 0, rc / c, np.nan)                       # adj->raw price factor
        raw_vmed = vmed / np.where(k > 0, k, np.nan) * 1.0
        raw_vmed = pd.DataFrame(v / np.where(k > 0, k, np.nan)).rolling(20, min_periods=10).median().shift(1).to_numpy()
        ext_ratio = (np.nan_to_num(ah) + np.nan_to_num(pm)) / raw_vmed
        ext_ratio[np.isnan(ah) & np.isnan(pm)] = np.nan
        pm_gap = pmpx / prc - 1
        del cols

    try:
        import sec_shares
        shares = sec_shares.load(mkt)
    except Exception as e:
        print("SEC shares unavailable:", e)
        shares = np.full_like(c, np.nan)

    # ---------------- the week's movers
    rows = []
    for t in wk:
        for sign in (1, -1):
            hit = np.where(ok[t] & (sign * ret[t] >= MOVE) & np.isfinite(ret[t]))[0]
            for n in hit:
                rows.append({
                    "date": D[t].date(), "sym": mkt.cols[n], "dir": "up" if sign > 0 else "down",
                    "ret": ret[t, n], "gap": gap[t, n], "intraday": intra[t, n], "clv": clv[t, n],
                    "rvol": rvol[t, n], "dollar_vol": dvol[t, n], "raw_close": rc[t, n], "prev_rclose": prc[t, n],
                    "ext_ratio": ext_ratio[t, n], "pm_gap": pm_gap[t, n],
                    "shares": shares[t, n] if np.isfinite(shares[t, n]) else np.nan,
                    "nxt_gap": nxt_gap[t, n] if t < fri_i else np.nan,
                    "nxt_o2c": nxt_o2c[t, n] if t < fri_i else np.nan,
                    "nxt_c2c": nxt_c2c[t, n] if t < fri_i else np.nan,
                    "to_fri": c[fri_i, n] / c[t, n] - 1 if t < fri_i else np.nan,
                    "cost": cost[t, n]})
    ev = pd.DataFrame(rows)
    ev["mcap"] = ev["shares"] * ev["raw_close"]

    # ---------------- news
    C.fetch_paper_log()
    prev_session = D[wk[0] - 1].date()
    start, _ = C.session_window(mon, prev_session)
    end = dt.datetime.combine(fri, dt.time(20, 0), C.NY).astimezone(dt.timezone.utc)
    days = [prev_session + dt.timedelta(days=i) for i in range((fri - prev_session).days + 2)]
    news = C.news_index(start, end, days)
    crawler_on = sorted({str(d) for d in days if C.crawler_signals(d)})
    sessions = [D[t].date() for t in wk]
    prev_of = {D[t].date(): D[t - 1].date() for t in wk}

    def news_for(sym, day):
        a_, b_ = C.session_window(day, prev_of[day])
        g = news[(news["sym"] == sym) & (news["t"] >= a_) & (news["t"] < b_)] if len(news) else news
        return g

    tags, heads, srcs, crawl_seen, crawl_has, shares_cr = [], [], [], [], [], []
    for r in ev.itertuples():
        g = news_for(r.sym, r.date)
        tag = C.best_tag(g["tag"]) if len(g) else "no news"
        tags.append(tag)
        gg = g[g["tag"] == tag] if len(g) else g
        heads.append(gg["title"].iloc[0][:110] if len(gg) else "")
        srcs.append(",".join(sorted({s.split(":")[0] for s in g["src"]})) if len(g) else "")
        cr = g[g["src"].str.startswith("crawler") & (~g["tag"].isin(C.IGNORED))] if len(g) else g
        crawl_has.append(bool(len(cr)))
        crawl_seen.append(cr["seen"].min() if len(cr) else pd.NaT)
        sh = g["shares"].dropna() if len(g) else pd.Series(dtype=float)
        shares_cr.append(sh.iloc[-1] if len(sh) else np.nan)
    ev["tag"], ev["headline"], ev["sources"] = tags, heads, srcs
    ev["crawler_news"], ev["crawler_seen"] = crawl_has, crawl_seen
    ev["shares"] = ev["shares"].fillna(pd.Series(shares_cr, index=ev.index))
    ev["mcap"] = ev["shares"] * ev["raw_close"]

    up = ev[ev["dir"] == "up"].copy()
    if not a.no_intraday and len(up):
        mcache = C.LOCAL / f"move_start-{fri}.pkl"
        ms = pd.read_pickle(mcache) if mcache.exists() else move_start_times(up)
        pd.to_pickle(ms, mcache)
        up["move_start"] = [ms.get((s, d), pd.NaT) for s, d in zip(up["sym"], up["date"])]
        up["crawler_lead_min"] = (up["move_start"] - up["crawler_seen"]).dt.total_seconds() / 60
    else:
        up["move_start"] = pd.NaT
        up["crawler_lead_min"] = np.nan

    def bucket_ext(x):
        if not np.isfinite(x):
            return "no data"
        return "<5%" if x < .05 else "5-20%" if x < .2 else "20-50%" if x < .5 else "50%+"

    def bucket_rvol(x):
        return "n/a" if not np.isfinite(x) else "<2x" if x < 2 else "2-5x" if x < 5 else "5-20x" if x < 20 else "20x+"

    def shape(g, i):
        return "gap & go" if g >= .05 and i > 0 else "gap & fade" if g >= .05 else "intraday run"

    def size(m, dv):
        if np.isfinite(m):
            return "<$300m" if m < 3e8 else "$300m-1bn" if m < 1e9 else "$1bn+"
        return "unknown (<$20m/day)" if dv < 2e7 else "unknown ($20m+/day)"

    for df in (ev, up):
        df["ext_b"] = df["ext_ratio"].map(bucket_ext)
        df["rvol_b"] = df["rvol"].map(bucket_rvol)
        df["shape"] = [shape(g, i) for g, i in zip(df["gap"], df["intraday"])]
        df["size"] = [size(m, d) for m, d in zip(df["mcap"], df["dollar_vol"])]
        df["nxt_o2c_net"] = df["nxt_o2c"] - df["cost"]

    # ---------------- history for the same buckets (2020 to the week before)
    hist_rows = []
    t0 = max(D.searchsorted(pd.Timestamp("2020-01-02")), 21)
    for t in range(t0, wk[0] - 1):
        hit = np.where(ok[t] & (ret[t] >= MOVE) & np.isfinite(nxt_o2c[t]))[0]
        if len(hit):
            hist_rows.append(pd.DataFrame({
                "gap": gap[t, hit], "intraday": intra[t, hit], "rvol": rvol[t, hit], "ext": ext_ratio[t, hit],
                "nxt_o2c": nxt_o2c[t, hit], "nxt_c2c": nxt_c2c[t, hit], "cost": cost[t, hit], "year": D[t].year}))
    hist = pd.concat(hist_rows, ignore_index=True)
    hist["ext_b"] = hist["ext"].map(bucket_ext)
    hist["rvol_b"] = hist["rvol"].map(bucket_rvol)
    hist["shape"] = [shape(g, i) for g, i in zip(hist["gap"], hist["intraday"])]
    hist["nxt_o2c_net"] = hist["nxt_o2c"] - hist["cost"]

    # ---------------- tables
    def summarise(df, by, histdf=None):
        g = df.groupby(by)
        t = pd.DataFrame({
            "movers": g.size(),
            "avg day move": g["ret"].mean(),
            "closed near high": g["clv"].apply(lambda s: (s >= .75).mean()),
            "next day long net (o2c)": g["nxt_o2c_net"].mean(),
            "next day close-to-close": g["nxt_c2c"].mean(),
            "n with next day": g["nxt_o2c"].count(),
            "up by Fri": g["to_fri"].apply(lambda s: (s > 0).mean() if s.count() else np.nan),
        })
        if histdf is not None and by in histdf:
            hg = histdf.groupby(by)
            t["history next day long net"] = hg["nxt_o2c_net"].mean()
            t["history n"] = hg.size()
        return t.sort_values("movers", ascending=False)

    def md(t, pct_cols=()):
        t = t.copy()
        for col in t.columns:
            if col in pct_cols:
                t[col] = t[col].map(lambda x: C.pct(x, 1))
            elif t[col].dtype.kind == "f":
                t[col] = t[col].map(lambda x: "" if not np.isfinite(x) else f"{x:,.0f}" if abs(x) >= 100 else f"{x:.2f}")
        return C.to_md(t)

    pcols = ("avg day move", "closed near high", "next day long net (o2c)", "next day close-to-close",
             "up by Fri", "history next day long net")

    # market mood
    def wret(sym):
        if sym not in mkt.cols:
            return np.nan
        n = int(np.where(mkt.cols == sym)[0][0])
        return c[fri_i, n] / c[wk[0] - 1, n] - 1
    idx = {s: wret(s) for s in ("SPY", "QQQ", "IWM", "DIA", "VIXY", "TLT", "GLD", "IBIT")}
    main_mask = mkt.main[fri_i]
    wk_ret = c[fri_i] / c[wk[0] - 1] - 1
    breadth = float(np.nanmean(wk_ret[main_mask] > 0))
    per_day = ev.groupby(["date", "dir"]).size().unstack(fill_value=0)

    # words that show up in movers' headlines far more than in all news (themes)
    def words(s):
        return set(re.findall(r"[a-z][a-z\-]{3,}", s.lower()))
    stop = {"announces", "announce", "company", "inc.", "corp", "with", "from", "that", "this", "will", "into",
            "their", "shares", "stock", "today", "results", "first", "report", "reports", "update", "news",
            "files", "filed", "common", "class", "holdings", "group", "global", "limited", "corporation"}
    # price alerts, law-firm adverts and the feed's own halt/borrow notices are not headlines
    news = news[~news["tag"].isin(C.IGNORED)] if len(news) else news
    allw = Counter(w for t_ in news["title"].dropna().unique() for w in words(t_) - stop) if len(news) else Counter()
    mov_titles = news[news["sym"].isin(set(up["sym"]))]["title"].dropna().unique() if len(news) else []
    # count each word once per stock, so one heavily covered ticker cannot dominate
    mv_news = news[news["sym"].isin(set(up["sym"]))].drop_duplicates(["sym", "title"]) if len(news) else news
    syms_l = {s_.lower() for s_ in mkt.cols}
    per_sym = {}
    for s_, t_ in zip(mv_news["sym"], mv_news["title"]):
        per_sym.setdefault(s_, set()).update(words(t_) - stop - syms_l)
    movw = Counter(w for ws in per_sym.values() for w in ws)
    tot_a, tot_m = max(sum(allw.values()), 1), max(sum(movw.values()), 1)
    lift = sorted(((w, n, (n / tot_m) / ((allw[w] + 1) / tot_a)) for w, n in movw.items() if n >= 3),
                  key=lambda x: -x[2])[:15]

    # crawler coverage of up-movers on days the crawler was stored
    cov = up[up["date"].astype(str).isin(crawler_on)]
    lead = cov["crawler_lead_min"].dropna()

    # ---------------- report
    out_dir = C.OUT / "weekly" / str(fri)
    out_dir.mkdir(parents=True, exist_ok=True)
    ev.drop(columns=["prev_rclose"]).to_csv(out_dir / "movers.csv", index=False)
    up.to_csv(out_dir / "up_movers.csv", index=False)

    L = [f"# Weekly pattern study: {mon} to {fri}", "",
         "Records only. Every stock that moved 10%+ in a day ($1+, $1m+ traded that day, no funds, no TJX). "
         "'Next day long net' = buy the next open, sell the next close, after IBKR Tiered fees and 0.15% slippage "
         "a side. History columns = the same bucket, all 10%+ up days 2020 to last week. "
         "A one-week pattern is a lead for the research loop, not evidence.", "",
         "_Research-loop per-trade figures quoted here are PROVISIONAL: the shared panel still lacks most stocks "
         "delisted since late 2022, and shorts were gated on borrow about 2.5x too cheap (audit, 11 Dec 2026)._", ""]
    L += ["## Market mood", "",
          " | ".join(f"{k} {C.pct(v, 1)}" for k, v in idx.items() if np.isfinite(v)), "",
          f"Breadth: {breadth:.0%} of liquid stocks ($20m+/day) rose on the week. "
          f"10%+ movers per day (up/down):", "", C.to_md(per_day), ""]
    L += ["## Biggest risers of the week", ""]
    top = pd.DataFrame({"sym": mkt.cols, "week": wk_ret, "dv": dvol[fri_i], "rc": rc[fri_i], "ok": ok[wk].any(0)})
    top = top[top["ok"] & np.isfinite(top["week"])].nlargest(20, "week")
    lines = ["| Stock | Week | Price | Catalysts this week (tag: headline) |", "|---|---|---|---|"]
    for r in top.itertuples():
        g = ev[(ev["sym"] == r.sym) & (ev["dir"] == "up")]
        story = "; ".join(f"{d:%a} {C.pct(x, 0)} {t}: {hd[:70]}" for d, x, t, hd in
                          zip(g["date"], g["ret"], g["tag"], g["headline"])) or "no 10% day (steady climb)"
        lines.append(f"| {r.sym} | {C.pct(r.week, 0)} | ${r.rc:.2f} | {story} |")
    L += lines + [""]
    L += ["## Up-movers by catalyst type", "", md(summarise(up, "tag"), pcols), ""]
    L += ["## Up-movers by after-hours + pre-market volume (vs normal daily volume)", "",
          md(summarise(up, "ext_b", hist), pcols), ""]
    L += ["## Up-movers by relative volume", "", md(summarise(up, "rvol_b", hist), pcols), ""]
    L += ["## Up-movers by shape (gap vs intraday)", "", md(summarise(up, "shape", hist), pcols), ""]
    L += ["## Up-movers by size (SEC shares x price)", "", md(summarise(up, "size"), pcols), ""]
    dn = ev[ev["dir"] == "down"]
    if len(dn):
        L += ["## Down-movers by catalyst type", "", md(summarise(dn, "tag"), pcols), ""]
    L += ["## Crawler coverage and speed", "",
          f"Crawler feed stored for: {', '.join(crawler_on) or 'none'}. On those days {len(cov)} up-movers; "
          f"crawler had real news (not just a price alert) for {int(cov['crawler_news'].sum())} "
          f"({cov['crawler_news'].mean():.0%})." if len(cov) else "No crawler data for this week.",
          ""]
    if len(lead):
        when = f"{lead.median():.0f} minutes before" if lead.median() >= 0 else f"{-lead.median():.0f} minutes after"
        L += [f"When the crawler had news on a mover, its median first sighting was {when} the price first traded "
              f"5% up ({len(lead)} cases); {(lead > 0).mean():.0%} were before the move, "
              f"{(lead > 15).mean():.0%} were 15+ minutes before.", ""]
    miss = up[(~up["crawler_news"]) & (up["tag"] != "no news") & up["date"].astype(str).isin(crawler_on)]
    if len(miss):
        L += ["Movers with news elsewhere (Alpaca) that the crawler did not have:", "",
              "| Day | Stock | Move | Tag | Headline |", "|---|---|---|---|---|"]
        L += [f"| {r.date} | {r.sym} | {C.pct(r.ret, 0)} | {r.tag} | {r.headline} |"
              for r in miss.sort_values("ret", ascending=False).head(12).itertuples()] + [""]
    if lift:
        L += ["## Data coverage", "",
          f"Extended-hours volume known for {up['ext_ratio'].notna().mean():.0%} of up-movers (the extended-hours "
          f"panel covers ~4,500 liquid stocks). SEC share count known for {up['shares'].notna().mean():.0%}. "
          f"{(up['tag'] == 'no news').mean():.0%} of up-movers had no headline in the crawler or Alpaca news. "
          "Units, warrants, rights, preferreds and funds are excluded.", ""]
    L += ["## Theme words (far more common in up-movers' headlines than in all news)", "",
              ", ".join(f"{w} ({n})" for w, n, _ in lift), ""]
    L += tracker_history(set(up["tag"]))
    L += earlier_weeks(fri, up, idx, breadth)
    (out_dir / "report.md").write_text("\n".join(L) + "\n")
    summary = {
        "week": [str(mon), str(fri)], "index_returns": {k: _f(v) for k, v in idx.items()}, "breadth": breadth,
        "up_movers": int(len(up)), "down_movers": int(len(dn)),
        "by_tag": summarise(up, "tag").reset_index().to_dict("records"),
        "by_ext": summarise(up, "ext_b", hist).reset_index().to_dict("records"),
        "by_shape": summarise(up, "shape", hist).reset_index().to_dict("records"),
        "crawler_share": _f(cov["crawler_news"].mean()) if len(cov) else None,
        "crawler_lead_median_min": _f(lead.median()) if len(lead) else None,
        "theme_words": [w for w, _, _ in lift],
        "no_news_share": _f((up["tag"] == "no news").mean()) if len(up) else None,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=1, default=str))
    print(out_dir / "report.md")


if __name__ == "__main__":
    main()
