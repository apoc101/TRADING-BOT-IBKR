"""Biotech news-cover check on headlines only (29 Apr to 4 Dec 2026), top-3 shorts a day (James, 5 Dec 2026: 8-Ks lag press releases)."""
import sys, re
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1])); sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import numpy as np, pandas as pd
from crash_short_intraday import BIO, BORROW, OUT, SLIP, fetch, picks
from crash_short_biocover import NEWS_DIR, POSITIVE
from direction_trades import alpaca_assets
CLIN = re.compile(r"\bFDA\b|clinical|trial|phase (?:1|2|3|I|II|III)\b|topline|top-line|endpoint|data readout|IND\b|BLA\b|NDA\b", re.I)
pk = picks(); pk = pk[(pk.signal >= pd.Timestamp("2026-04-28")) & pk.entry.notna()].sort_values(["t", "rank"])
last, keep = {}, []
for r in pk.itertuples():
    keep.append(not (r.symbol in last and r.t - last[r.symbol] < 5))
    if keep[-1]: last[r.symbol] = r.t
pk = pk[np.array(keep)].copy()
names = alpaca_assets().set_index("symbol")["name"]
sec = pd.read_csv(OUT / "sec" / "tickers.csv.gz").drop_duplicates("ticker").set_index("ticker")["name"]
pk["name"] = [names.get(s, sec.get(s, "")) for s in pk.symbol]
pk["bio"] = pk.name.fillna("").str.contains(BIO)
bio = pk[pk.bio].copy()
news = pd.concat([pd.read_csv(f, usecols=["created_at", "symbols", "headline"]) for f in sorted(NEWS_DIR.glob("news_*.csv.gz"))])
news["sym"] = news.symbols.fillna("").str.split(","); news = news[news.sym.str.len() <= 2].explode("sym")
news = news[news.sym.isin(set(bio.symbol))].copy()
news["ny"] = pd.to_datetime(news.created_at, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
news["positive"] = news.headline.fillna("").str.contains(POSITIVE); news["clinical"] = news.headline.fillna("").str.contains(CLIN)
rows = []
for r in bio.itertuples():
    b = fetch(r.symbol, r.entry, r.day10)
    for h in (5, 10):
        end = (r.day5 if h == 5 else r.day10) + pd.Timedelta(days=1)
        w = b[(b.t >= r.entry) & (b.t < end)]
        if len(w) == 0: continue
        ep = w.o.iloc[0]; held = 1 - w.c.iloc[-1] / ep
        nn = news[(news.sym == r.symbol) & (news.ny > r.signal + pd.Timedelta(hours=16)) & (news.ny < end)].sort_values("ny")
        for kind in ("positive", "clinical"):
            hit = nn[nn[kind]]
            cov, head, when = held, "", None
            if len(hit):
                nxt = w[w.t > hit.ny.iloc[0]]
                if len(nxt):
                    cov, head, when = 1 - nxt.o.iloc[0] / ep, hit.headline.iloc[0], hit.ny.iloc[0]
            rows.append(dict(signal=r.signal.date(), symbol=r.symbol, rank=r.rank, hold=h, kind=kind, held=held, covered=cov,
                             fired=bool(head), when=when, headline=head))
t = pd.DataFrame(rows)
print("biotech shorts (ranks 1-3, no repeats) since 28 Apr 2026:", bio.shape[0], "of", pk.shape[0], "shorts")
for h in (5, 10):
    for kind in ("positive", "clinical"):
        x = t[(t.hold == h) & (t.kind == kind)]; f = x[x.fired]
        print(f"hold {h}, trigger={kind}: fired on {len(f)}/{len(x)}; those: covered {f.covered.mean():+.2%} vs held {f.held.mean():+.2%}; "
              f"all biotech shorts: held {x.held.mean():+.2%} vs with rule {x.covered.mean():+.2%}")
pd.set_option("display.width", 250, "display.max_colwidth", 100)
print(t[(t.hold == 5) & t.fired].round(3).to_string(index=False))
t.to_csv(OUT / "biocover_from_april.csv", index=False)
