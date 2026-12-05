"""Third variant (James, 5 Dec 2026): keep biotech shorts, but cover at once on positive trial / FDA news.

Shorts: rank-1 crash-prone liquid in-play name a day, no repeat shorts (same as crash_short_intraday.py), fixed
exit at the day-5 or day-10 close, 15-minute bars.
News trigger for a biotech/health short while it is open:
  2026 (29 Apr to 4 Dec, the only headline history): a single-stock Alpaca/fiscal.ai headline matching positive
       trial or FDA wording (POSITIVE below); cover at the open of the first 15-minute bar after it
       (the next regular-session open if it lands outside hours).
  2022-25 stand-in: a new 8-K with item 7.01 or 8.01 (press release) on a biotech short; same cover rule from the
       EDGAR acceptance time (often minutes to hours after the wire release, so this is conservative).
Variants compared: all names / no biotech / biotech kept with news cover.
Usage: python -I research/movers/crash_short_biocover.py   (after crash_short_intraday.py has cached bars)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from crash_short_intraday import BIO, BORROW, OUT, SLIP, SPLIT, START, fetch, picks  # noqa: E402

NEWS_DIR = Path("/mnt/project-files/backtesting-data/2026-12-04 news history/alpaca_news")
POSITIVE = re.compile(r"FDA (?:approv|clear|grant|accept)|approval (?:from|by) (?:the )?FDA|receives? (?:FDA|EMA)|"
                      r"positive (?:topline|top-line|results|data|interim|phase)|met (?:its |the )?primary endpoint|"
                      r"statistically significant|breakthrough therapy|fast track|orphan drug|priority review|"
                      r"successful (?:phase|trial|study)|achieve[sd]? (?:the )?primary endpoint", re.I)


def main():
    pk = picks()
    pk = pk[(pk.signal >= START) & pk.entry.notna()]
    r1 = pk[pk["rank"] == 1].sort_values("t").copy()
    last, keep = {}, []
    for r in r1.itertuples():
        keep.append(not (r.symbol in last and r.t - last[r.symbol] < 5))
        if keep[-1]:
            last[r.symbol] = r.t
    r1 = r1[np.array(keep)].copy()
    from direction_trades import alpaca_assets
    names = alpaca_assets().set_index("symbol")["name"]
    sec = pd.read_csv(OUT / "sec" / "tickers.csv.gz").drop_duplicates("ticker").set_index("ticker")["name"]
    r1["name"] = [names.get(s, sec.get(s, "")) for s in r1.symbol]
    r1["bio"] = r1.name.fillna("").str.contains(BIO)
    bio_syms = set(r1.symbol[r1.bio])

    # news times per symbol
    k8 = pd.read_csv(OUT / "sec" / "sec_8k.csv.gz", usecols=["ticker", "accepted", "items"])
    k8 = k8[k8.ticker.isin(bio_syms) & k8["items"].fillna("").str.contains(r"7\.01|8\.01")].copy()
    k8["ny"] = pd.to_datetime(k8.accepted).dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
    news = pd.concat([pd.read_csv(f, usecols=["created_at", "symbols", "headline"]) for f in sorted(NEWS_DIR.glob("news_*.csv.gz"))])
    news["sym"] = news.symbols.fillna("").str.split(",")
    news = news[news.sym.str.len() <= 2].explode("sym")
    news = news[news.sym.isin(bio_syms) & news.headline.fillna("").str.contains(POSITIVE)].copy()
    news["ny"] = pd.to_datetime(news.created_at, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    ev = {"8k": k8.groupby("ticker").ny.apply(lambda s: np.sort(s.values)).to_dict(),
          "headline": news.groupby("sym").ny.apply(lambda s: np.sort(s.values)).to_dict()}
    heads = news.set_index(["sym", "ny"]).headline

    rows, detail = [], []
    for r in r1.itertuples():
        b = fetch(r.symbol, r.entry, r.day10)
        if len(b) == 0:
            continue
        shares = max(np.floor(500 / r.raw_close), 1)
        comm = min(max(0.0035 * shares, 0.35), 0.01 * shares * r.raw_close) + 0.0032 * shares
        fee = 2 * comm / (shares * r.raw_close) + 2 * SLIP[r.tier]
        for h in (5, 10):
            end = (r.day5 if h == 5 else r.day10) + pd.Timedelta(days=1)
            w = b[(b.t >= r.entry) & (b.t < end)]
            if len(w) == 0:
                continue
            ep = w.o.iloc[0]
            base = 1 - w.c.iloc[-1] / ep
            cover, why = base, "held"
            if r.bio:
                src = "headline" if r.entry >= pd.Timestamp("2026-04-29") else "8k"
                times = ev[src].get(r.symbol, np.array([], dtype="datetime64[ns]"))
                sig_close = r.signal + pd.Timedelta(hours=16)
                hit = times[(times > np.datetime64(sig_close)) & (times < np.datetime64(end))]
                if len(hit):
                    nxt = w[w.t > pd.Timestamp(hit[0])]
                    if len(nxt):
                        cover, why = 1 - nxt.o.iloc[0] / ep, f"covered on {src}"
                        if src == "headline":
                            detail.append(dict(signal=r.signal.date(), symbol=r.symbol, hold=h, news_time=pd.Timestamp(hit[0]),
                                               headline=heads.get((r.symbol, pd.Timestamp(hit[0])), ""),
                                               covered=round(cover, 4), if_held=round(base, 4)))
            days = h
            rows.append(dict(signal=r.signal, symbol=r.symbol, bio=r.bio, hold=h, held=base - fee - BORROW[r.tier] * days / 252,
                             news_cover=cover - fee - BORROW[r.tier] * days / 252, why=why))
    t = pd.DataFrame(rows)
    out = []
    for h in (5, 10):
        x = t[t.hold == h]
        for lab, v in (("all names (hold)", x.held), ("no biotech", x.held[~x.bio]),
                       ("biotech kept, cover on positive trial/FDA news", x.news_cover)):
            s = x.loc[v.index]
            for per, m in (("2022-Nov 2025", s.signal < SPLIT), ("Dec 2025-Dec 2026", s.signal >= SPLIT)):
                vv = v[m.values]
                yrs = vv.groupby(s.signal[m.values].dt.year).mean()
                out.append(dict(max_hold=h, variant=lab, period=per, n=len(vv), net=vv.mean(), median=vv.median(),
                                win=(vv > 0).mean(), years=" ".join(f"{y}:{q:+.1%}" for y, q in yrs.items())))
        bio = x[x.bio]
        nb = bio[bio.why != "held"]
        print(f"hold {h}: {len(bio)} biotech shorts, news cover fired on {len(nb)} "
              f"(those made {nb.news_cover.mean():+.2%} covered vs {nb.held.mean():+.2%} if held); "
              f"biotech shorts overall {bio.held.mean():+.2%} held vs {bio.news_cover.mean():+.2%} with the cover rule")
    res = pd.DataFrame(out)
    pd.set_option("display.width", 220, "display.max_colwidth", 120)
    print(res.round(4).to_string(index=False))
    res.to_csv(OUT / "biocover_summary.csv", index=False)
    d = pd.DataFrame(detail)
    if len(d):
        print("\n2026 headline covers:\n", d[d.hold == 5].to_string(index=False))
        d.to_csv(OUT / "biocover_headlines.csv", index=False)


if __name__ == "__main__":
    main()
