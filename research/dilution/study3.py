"""Third pass: the share-count signal with stock splits, filing typos and merger-size jumps removed
(dilution_clean_short, one new idea, same grid). Also counts how many original picks were such artefacts."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "autolab")); sys.path.insert(0, str(HERE.parents[1] / "src"))
sys.path.insert(0, str(HERE))
import data, controls, sec_shares                                  # noqa: E402
from engine import Market                                          # noqa: E402
from controls import buckets, tstat, deflated_sharpe, random_benchmark  # noqa: E402
from families import BY_NAME, Family, tier_mask, _top_k, _month_ends, share_change  # noqa: E402
import study                                                       # noqa: E402  (walk_forward, add_real, real_fees)
OUT = Path(sys.argv[1])
mkt = Market(data.load_shared(30), data.funds())
L, LAG = 252, 130


def clean_change(mkt):
    sh = sec_shares.load(mkt)
    r = mkt.rc / mkt.c
    step = np.zeros(sh.shape, bool)
    step[1:] = np.abs(r[1:] / r[:-1] - 1) > 0.07                 # a split (or reverse split) day
    cs = np.cumsum(np.nan_to_num(step), axis=0)
    recent = np.zeros(sh.shape, bool)
    w = L + LAG
    recent[w:] = (cs[w:] - cs[:-w]) > 0
    recent[:w] = True
    ch = np.full(sh.shape, np.nan)
    ch[L:] = sh[L:] / sh[:-L] - 1
    ch[recent] = np.nan
    ch[ch > 2.0] = np.nan                                        # 3x+ in a year: split, typo or merger, not an offering
    return ch


CH = clean_change(mkt)
OLD = share_change(mkt)
me = _month_ends(mkt)
old_sig = np.nan_to_num(OLD[me]) >= 0.2
art = old_sig & ~(np.nan_to_num(CH[me]) >= 0.2) & tier_mask(mkt, "main")[me]
tot = old_sig & tier_mask(mkt, "main")[me]
print("main-tier month-end 20%+ growers flagged as artefacts:", int(art.sum()), "of", int(tot.sum()))


def s_clean(mkt, tier, grow, k):
    score = np.where(CH >= grow, CH, np.nan)
    return _top_k(score, _month_ends(mkt), tier_mask(mkt, tier), k)


fam = Family("dilution_clean_short", "dilution_short with splits, typos and merger-size jumps removed.", -1,
             BY_NAME["dilution_short"].grid, s_clean, ("grow", "k"), borrow={"main": 0.05, "small": 0.15})
fees = study.real_fees()
c = controls.counts(); n_ideas = c["historic_ideas"] + c["external_ideas"] + c["loop_ideas"] + 3
res = {"artefacts_main": [int(art.sum()), int(tot.sum())]}
for tier in ("main", "small"):
    sims, oos, picks = study.walk_forward(mkt, fam, tier)
    oos = study.add_real(oos, fees, mkt)
    rr = np.zeros(200); w = 0
    for v, g in oos.groupby("variant"):
        rr += random_benchmark(mkt, g, sims[v][1], tier_mask(mkt, tier)) * len(g); w += len(g)
    rr /= w
    r = {"picks": picks, "n": len(oos), "mean": float(oos.net.mean()), "win": float((oos.net > 0).mean()),
         "t": tstat(buckets(oos, int(oos.hold.max()))), "random_net": float(rr.mean()),
         "random_p": float((rr >= oos.net.mean()).mean()), "dsr": deflated_sharpe(buckets(oos, int(oos.hold.max())), n_ideas),
         "by_year": {int(y): [int(len(g)), float(g.net.mean())] for y, g in oos.groupby("year")},
         "real_cov": [int(oos.net_real.notna().sum()), float(oos.net_real.mean())],
         "grid": [[p, len(tr), float(tr.net.mean()), tstat(buckets(tr, rule.hold))] for p, rule, tr in sims]}
    res[tier] = r
    print(tier, json.dumps(r, default=str)[:1500], flush=True)
    oos.drop(columns=["ti", "ni"]).assign(tier=tier).to_csv(OUT / f"dilution_clean_{tier}_trades.csv", index=False)
(OUT / "results3.json").write_text(json.dumps(res, indent=1, default=str))
