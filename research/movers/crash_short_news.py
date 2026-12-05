"""Cover or hold when news lands on an open crash-prone short? (James, 5 Dec 2026)

Grid: how far the short is up or down when the news arrives  x  what kind of news it is.
Value of covering = (cover at the first open after the news) - (hold to the planned exit), per trade.

Part A  SEC 8-Ks, test years 2022 to 28 Nov 2025: shorts = bottom-3 liquid in-play picks with no repeat shorts
        (crash_short_trades.csv from direction_trades.py), news window = signal close to the close of day 10.
Part B  Alpaca / fiscal.ai headlines, 29 Apr to 4 Dec 2026 (all the headline history there is; inside the
        locked holdout, so descriptive only): bottom-3 picks re-scored with the frozen model.
Position state = short P/L at the last close before the cover open.
Usage: python -I research/movers/crash_short_news.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from autolab import data as ad  # noqa: E402

OUT = Path.home() / ".cache" / "movers"
NEWS_DIR = Path("/mnt/project-files/backtesting-data/2026-12-04 news history/alpaca_news")
STATE_BINS = [-np.inf, -0.20, -0.05, 0.05, 0.20, np.inf]
STATE_LABELS = ["losing 20%+", "losing 5-20%", "flat (+/-5%)", "up 5-20%", "up 20%+"]
K8_ORDER = [("3.02", "share sale (dilution)"), ("3.01", "listing notice"), ("2.02", "results"),
            ("1.01", "agreement / deal"), ("2.03", "new debt"), ("5.02", "exec change"), ("5.07", "shareholder vote"),
            ("7.01", "press release / news"), ("8.01", "press release / news")]
HEAD_TYPES = [
    ("offering / dilution", r"public offering|registered direct|private placement|at-the-market|\bATM\b|prices? .*offering|warrants?\b|pricing of"),
    ("listing risk / reverse split", r"reverse (?:stock )?split|nasdaq (?:notice|deficiency)|minimum bid|delist|non-?compliance"),
    ("crypto / treasury", r"bitcoin|crypto|digital asset|treasury (?:strategy|reserve)|token|ethereum|solana|\bXRP\b"),
    ("FDA / clinical", r"\bFDA\b|clinical|phase (?:1|2|3|I|II|III)\b|trial"),
    ("results", r"(?:reports?|posts?|announces?) .*(?:quarter|Q[1-4]|results|earnings)|revenue"),
    ("acquisition / merger", r"acquir|merger|business combination|to be acquired"),
    ("deal / contract / partnership", r"partner|agreement|collaborat|contract|order\b|MOU|memorandum|letter of intent|LOI\b|launch"),
    ("buyback", r"buyback|repurchase"),
    ("analyst", r"upgrade|downgrade|price target|initiat"),
]


def open_index(dates, ts_ny):
    """Index of the first regular-session open after each New York timestamp."""
    day = ts_ny.dt.normalize()
    i = dates.searchsorted(day.values)
    same = (i < len(dates)) & (dates[np.minimum(i, len(dates) - 1)] == day.values)
    after_open = ((ts_ny.dt.hour * 60 + ts_ny.dt.minute) >= 570).values
    return i + (same & after_open).astype(int)


def grid(ev, label):
    ev = ev.copy()
    ev["state"] = pd.cut(ev.state_pnl, STATE_BINS, labels=STATE_LABELS)
    print(f"\n== {label}: value of covering at the next open vs holding (mean; cover better %; n)")
    for hold in [c for c in ("hold5", "hold10") if c in ev]:
        ev["gain"] = ev.cover - ev[hold]
        t = ev.pivot_table(index="type", columns="state", values="gain", aggfunc=["mean", "count"], observed=False)
        better = ev.assign(b=ev.gain > 0).pivot_table(index="type", columns="state", values="b", aggfunc="mean", observed=False)
        rows = []
        for typ in t.index:
            r = {"news type": typ}
            for s in STATE_LABELS:
                n = t[("count", s)].get(typ, 0)
                r[s] = "" if not n else f"{t[('mean', s)][typ]:+.1%} ({better[s][typ]:.0%}, {int(n)})"
            g = ev[ev.type == typ].gain
            r["all"] = f"{g.mean():+.1%} ({(g > 0).mean():.0%}, {len(g)})"
            rows.append(r)
        g = ev.gain
        rows.append({"news type": "ALL NEWS", **{s: (lambda x: f"{x.mean():+.1%} ({(x > 0).mean():.0%}, {len(x)})" if len(x) else "")(
            ev[ev.state == s].gain) for s in STATE_LABELS}, "all": f"{g.mean():+.1%} ({(g > 0).mean():.0%}, {len(g)})"})
        tab = pd.DataFrame(rows)
        print(f"-- vs {hold.replace('hold', 'holding to the close of day ')}")
        print(tab.to_string(index=False))
        tab.to_csv(OUT / f"news_grid_{label.split()[0].lower()}_{hold}.csv", index=False)
    return ev


def outcomes(O, C, t0, n0, k_open, ep):
    k = np.asarray(k_open)
    cover = 1 - O[t0 + k, n0] / ep
    state = 1 - C[t0 + k - 1, n0] / ep
    return cover, state


def main():
    p = ad.load_shared(30)
    dates, cols = p["close"].index, list(p["close"].columns)
    ci = {s: j for j, s in enumerate(cols)}
    O, C = p["open"].to_numpy("float64"), p["close"].to_numpy("float64")

    # ---------------- Part A: 8-Ks, test years ----------------
    tr = pd.read_csv(OUT / "crash_short_trades.csv", parse_dates=["date"])
    tr = tr[~tr.repeat].copy()
    tr["t"] = dates.get_indexer(tr.date)
    tr["n"] = tr.symbol.map(ci)
    tr = tr[(tr.t >= 0) & tr.n.notna()].reset_index(drop=True)
    tr["n"] = tr.n.astype(int)
    k8 = pd.read_csv(OUT / "sec" / "sec_8k.csv.gz", usecols=["ticker", "accepted", "items"])
    k8 = k8[k8.ticker.isin(set(tr.symbol))].copy()
    k8["ny"] = pd.to_datetime(k8.accepted).dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
    k8["oi"] = open_index(dates, k8.ny)
    items = k8["items"].fillna("")
    k8["type"] = "other"
    for code, lab in reversed(K8_ORDER):
        k8.loc[items.str.contains(re.escape(code)), "type"] = lab
    m = tr.reset_index().merge(k8[["ticker", "ny", "oi", "type"]], left_on="symbol", right_on="ticker")
    m["k"] = m.oi - m.t
    m = m[(m.ny.values > (m.date + pd.Timedelta(hours=16)).values) & (m.k >= 2) & (m.k <= 10)]
    m = m.sort_values(["index", "k"]).drop_duplicates("index")  # first news during the hold
    t0, n0 = m.t.values, m.n.values
    ep = O[t0 + 1, n0]
    m["cover"], m["state_pnl"] = outcomes(O, C, t0, n0, m.k.values, ep)
    m["hold5"] = np.where(m.k <= 5, 1 - C[t0 + 5, n0] / ep, np.nan)
    m["hold10"] = 1 - C[t0 + 10, n0] / ep
    print(f"Part A: {len(tr)} shorts (2022 to Nov 2025), {len(m)} had a new 8-K between day 2 and day 10")
    a = grid(m, "8-K filings 2022-25")

    # ---------------- Part B: headlines, Apr-Dec 2026 ----------------
    import direction as di
    B = di.build(live=True)
    XM, ti, ni, d, up, dn, RC, dv = (B[k] for k in ("XM", "ti", "ni", "d", "up", "dn", "RC", "dv"))
    from sklearn.ensemble import HistGradientBoostingClassifier
    design = d <= di.DESIGN_END
    kw = dict(max_depth=3, learning_rate=0.05, max_iter=250, min_samples_leaf=300, l2_regularization=1.0, random_state=0)
    cu = HistGradientBoostingClassifier(**kw).fit(XM[design], up[design])
    cd = HistGradientBoostingClassifier(**kw).fit(XM[design], dn[design])
    sel = d >= pd.Timestamp("2026-04-28")
    sc = np.log(cu.predict_proba(XM[sel])[:, 1] + 1e-6) - np.log(cd.predict_proba(XM[sel])[:, 1] + 1e-6)
    rc, dvv = RC[ti[sel], ni[sel]], dv[ti[sel], ni[sel]]
    liq = (rc >= 5) & (dvv >= 3e6)
    df = pd.DataFrame({"t": ti[sel], "n": ni[sel], "date": d[sel], "sc": sc})[liq]
    df["rank"] = df.groupby("t").sc.rank(method="first")
    pk = df[df["rank"] <= 3].sort_values(["t", "rank"])
    last, keep = {}, []
    for r in pk.itertuples():
        keep.append(not (r.n in last and r.t - last[r.n] < 5))
        if keep[-1]:
            last[r.n] = r.t
    pk = pk[np.array(keep) & (pk.t + 1 < len(dates))].copy()
    pk["symbol"] = np.array(cols)[pk.n.values]
    news = pd.concat([pd.read_csv(f, usecols=["created_at", "symbols", "headline"]) for f in sorted(NEWS_DIR.glob("news_*.csv.gz"))])
    news["syms"] = news.symbols.fillna("").str.split(",")
    news = news[news.syms.str.len() <= 3].explode("syms")
    news = news[news.syms.isin(set(pk.symbol))]
    news["ny"] = pd.to_datetime(news.created_at, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    news["oi"] = open_index(dates, news.ny)
    h = news.headline.fillna("")
    news["type"] = "other"
    for lab, pat in reversed(HEAD_TYPES):
        news.loc[h.str.contains(pat, flags=re.I, regex=True), "type"] = lab
    mb = pk.reset_index().merge(news[["syms", "ny", "oi", "type", "headline"]], left_on="symbol", right_on="syms")
    mb["k"] = mb.oi - mb.t
    mb = mb[(mb.ny.values > (mb.date + pd.Timedelta(hours=16)).values) & (mb.k >= 2) & (mb.k <= 5)]
    mb = mb.sort_values(["index", "k"]).drop_duplicates("index")
    T = len(dates)
    ok = mb.t + 5 < T
    mb = mb[ok]
    t0, n0 = mb.t.values, mb.n.values
    ep = O[t0 + 1, n0]
    mb["cover"], mb["state_pnl"] = outcomes(O, C, t0, n0, mb.k.values, ep)
    mb["hold5"] = 1 - C[t0 + 5, n0] / ep
    print(f"\nPart B: {len(pk)} shorts since 28 Apr 2026, {len(mb)} had a single-stock headline between day 2 and day 5")
    b = grid(mb, "Headlines Apr-Dec 2026")
    a.to_csv(OUT / "news_events_8k.csv", index=False)
    b.to_csv(OUT / "news_events_headlines.csv", index=False)
    print("\nExamples (2026):")
    pd.set_option("display.width", 250, "display.max_colwidth", 110)
    print(b.sort_values("ny").tail(15)[["ny", "symbol", "type", "state_pnl", "cover", "hold5", "headline"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
