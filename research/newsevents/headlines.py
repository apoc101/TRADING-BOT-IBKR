"""Headline news types since 29 Apr 2026 (Alpaca news, source fiscal.ai): what each type did next.

DESCRIPTIVE ONLY. The headline history starts on 29 Apr 2026, which is inside the locked holdout
(1 Dec 2025 on), so nothing here can pass the referee; it shows which news types look worth
scoring going forward and gives the news lab a prior. Same timing as the filing study: news
before 16:00 New York reacts that day, later news the next trading day; entry at the open after
the reaction day's close; IBKR Tiered fees plus spread; compared with the average stock in the
same size tier over the same days ("excess").

    AUTOLAB_DIR=... SEC_DIR=... python research/newsevents/headlines.py NEWS_DIR
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import run as study                                   # sets up paths to autolab
from data import build_panel, funds
from engine import Market, fees_pct
import sec_events as se

TYPES = {
    "fda_approval": r"\bFDA (?:approv|clear|grants?)|\bapproval from (?:the )?FDA|receives? FDA",
    "acquired": r"\bto be acquired\b|\bagrees? to be (?:acquired|bought)|\bto sell itself|\btake[- ]private",
    "acquires": r"\b(?:to acquire|acquires|completes acquisition|to buy)\b",
    "offering": r"\b(?:public offering|registered direct|private placement|at-the-market|ATM program|prices? .*offering)",
    "upgrade": r"\bupgrades?\b",
    "downgrade": r"\bdowngrades?\b",
    "pt_raise": r"\b(?:raises?|lifts?|boosts?) (?:its )?(?:price )?target",
    "pt_cut": r"\b(?:cuts?|lowers?|trims?|reduces?) (?:its )?(?:price )?target",
    "guidance_up": r"\b(?:raises?|lifts?|boosts?|increases?|ups) (?:its |full[- ]year |fy\S* |annual )*(?:guidance|outlook|forecast)",
    "guidance_down": r"\b(?:cuts?|lowers?|trims?|reduces?|withdraws?) (?:its |full[- ]year |fy\S* |annual )*(?:guidance|outlook|forecast)",
    "buyback": r"\b(?:buyback|repurchase)",
    "contract": r"\b(?:awarded|wins?|secures?) .*(?:contract|order)\b",
    "partnership": r"\b(?:partners? with|partnership|collaborat)",
    "earnings": r"\b(?:reports?|posts?|announces?) .*(?:quarter|Q[1-4]|results|earnings)",
    "dividend": r"\bdividend\b",
    "exec_change": r"\b(?:CEO|CFO|chief executive|chief financial) .*(?:resign|step|depart|retire|appoint|named)",
    "lawsuit": r"\b(?:lawsuit|class action|sues|sued|investigation|subpoena)",
}
HOLDS = (1, 5)


def classify(h: pd.Series) -> pd.DataFrame:
    return pd.DataFrame({k: h.str.contains(p, flags=re.I, regex=True) for k, p in TYPES.items()})


def main():
    news_dir = Path(sys.argv[1])
    sec = Path(study.os.environ.get("SEC_DIR", study.ROOT / "sec"))
    mkt = Market(build_panel(30.0), funds())
    study.size_tiers(mkt, sec)
    n = pd.concat([pd.read_csv(f) for f in sorted(news_dir.glob("news_*.csv.gz"))], ignore_index=True)
    n = n[n["symbols"].notna() & ~n["symbols"].astype(str).str.contains(",")]
    t = pd.to_datetime(n["created_at"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    late = (t.dt.hour * 60 + t.dt.minute) >= 16 * 60
    n["ri"] = se._reaction_index(mkt.dates, t, late)
    n["ni"] = n["symbols"].map({s: j for j, s in enumerate(mkt.cols)})
    n = n[n["ni"].notna() & (n["ri"] < mkt.T - 1)].copy()
    n["ni"] = n["ni"].astype(int)
    cls = classify(n["headline"].fillna(""))
    tier = np.where(mkt.main[n["ri"], n["ni"]], "main", np.where(mkt.small[n["ri"], n["ni"]], "small", ""))
    n["tier"] = tier
    n = n[n["tier"] != ""]
    cls = cls.loc[n.index]
    rows = []
    for h in HOLDS:
        ei = n["ri"].to_numpy() + 1
        xi = np.minimum(ei + h - 1, mkt.T - 1)
        ok = ei + h - 1 < mkt.T
        ni = n["ni"].to_numpy()
        entry, exit_ = mkt.o[ei, ni], mkt.c[xi, ni]
        gross = exit_ / entry - 1
        raw = mkt.rc[n["ri"].to_numpy(), ni]
        slip = np.where(n["tier"] == "main", 0.0005, 0.0015)
        net = gross - fees_pct(np.where(raw > 0, raw, entry)) - 2 * slip
        # baseline: average stock in the same tier over the same days
        base = np.full(len(n), np.nan)
        for tname, mask in (("main", mkt.main), ("small", mkt.small)):
            sel = (n["tier"] == tname).to_numpy()
            for k in np.unique(ei[sel & ok]):
                m = mask[k - 1] & np.isfinite(mkt.o[k]) & np.isfinite(mkt.c[min(k + h - 1, mkt.T - 1)])
                r = np.nanmean(mkt.c[min(k + h - 1, mkt.T - 1), m] / mkt.o[k, m] - 1)
                base[sel & (ei == k)] = r
        df = pd.DataFrame({"tier": n["tier"].to_numpy(), "gross": gross, "net": net, "excess": gross - base, "ok": ok & np.isfinite(gross),
                           "key": n["ri"].to_numpy() * 100000 + ni})
        for typ in TYPES:
            for tname in ("main", "small"):
                d = df[cls[typ].to_numpy() & (df["tier"] == tname) & df["ok"]]
                d = d.drop_duplicates("key")                # one event per stock per day
                if len(d) < 10:
                    continue
                rows.append({"type": typ, "tier": tname, "hold_days": h, "events": len(d),
                             "per_week": len(d) / ((mkt.dates[-1] - pd.Timestamp("2026-04-29")).days / 7),
                             "net": float(d["net"].mean()), "excess": float(d["excess"].mean()),
                             "t_excess": float(d["excess"].mean() / d["excess"].std(ddof=1) * np.sqrt(len(d))) if d["excess"].std(ddof=1) > 0 else 0.0,
                             "win": float((d["net"] > 0).mean())})
    out = pd.DataFrame(rows).sort_values(["hold_days", "net"], ascending=[True, False])
    rep = study.REPORTS
    rep.mkdir(exist_ok=True)
    out.to_csv(rep / "headline_types.csv", index=False)
    L = ["# Headline news types since 29 Apr 2026 (descriptive only; inside the locked holdout)", "",
         f"{len(n)} single-stock headlines on tradable stocks, {n['headline'].notna().sum()} classified by keyword.", ""]
    for h in HOLDS:
        L += [f"## Hold {h} day(s), entry at the next open after the reaction day", "",
              "| Type | Tier | Events | Per week | Net/trade | Excess vs tier | t | Win |", "|---|---|---|---|---|---|---|---|"]
        for _, r in out[out["hold_days"] == h].iterrows():
            L.append(f"| {r['type']} | {r['tier']} | {r['events']} | {r['per_week']:.1f} | {100 * r['net']:+.2f}% | "
                     f"{100 * r['excess']:+.2f}% | {r['t_excess']:.1f} | {100 * r['win']:.0f}% |")
        L.append("")
    (rep / "headline_types.md").write_text("\n".join(L))
    try:
        for f in ("headline_types.md", "headline_types.csv"):
            (study.SHARE / f).write_bytes((rep / f).read_bytes())
    except OSError as e:
        print("project-files copy skipped:", e)
    print("\n".join(L[:60]))


if __name__ == "__main__":
    main()
