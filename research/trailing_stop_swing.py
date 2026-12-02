"""Swing version of the trailing-stop idea on daily data, design period only (2015-11-23 to 2020-12-31).
Every stock-day scoring 70+ with a setup, bought at the next open; stop -2.5%, 10-day limit; sell at the target
versus trailing a stop under the highest close once the target is reached. Before fees (fees are the same either way)."""
import pickle, warnings, numpy as np, pandas as pd
from tradebot.config import load_rulebook
from tradebot.scoring.engine import build_panel
warnings.filterwarnings('ignore'); pd.set_option('display.width',250)
rules=load_rulebook(); d=pickle.load(open('data/cache/daily.pkl','rb')); p=build_panel(d,rules,end='2020-12-31')
days=p.close.index; a=days.get_indexer([pd.Timestamp('2015-11-23')],method='bfill')[0]
O,H,L,C=[x.to_numpy(float) for x in (p.open,p.high,p.low,p.close)]
sig=((p.score>=70)&p.eligible&(p.setup_kind>0)).to_numpy(); sig[:a]=False
ii,jj=np.where(sig); rng=np.random.default_rng(1); pick=rng.choice(len(ii),min(40000,len(ii)),replace=False)
def run(tp,sl,trail):
    out=[]
    for s,j in zip(ii[pick],jj[pick]):
        if s+11>=len(days) or not np.isfinite(O[s+1,j]): continue
        e=O[s+1,j]; stop=e*(1-sl/100); trailing=False; peak=0
        for k in range(s+1,s+11):
            o,h,l,c=O[k,j],H[k,j],L[k,j],C[k,j]
            if not np.isfinite(c): r=np.nan; break
            if l<=stop: r=min(stop,o)/e-1; break
            if h>=e*(1+tp/100):
                if trail is None: r=max(e*(1+tp/100),o)/e-1; break
                trailing=True
            if trailing: peak=max(peak,h); stop=max(stop,peak*(1-trail/100))
            r=c/e-1
        out.append(r)
    return np.array(out)
print('signals',len(ii),'sampled',len(pick))
for tp,sl in [(5,2.5),(10,2.5),(5,5)]:
    g0=run(tp,sl,None); row=f"+{tp}/-{sl}: sell at target {np.nanmean(g0)*100:5.2f}% (win {np.nanmean(g0>0)*100:.0f}%)"
    for tr in [1.5,2.5,4]:
        g=run(tp,sl,tr); row+=f" | trail {tr}: {np.nanmean(g)*100:5.2f}% (better {np.nanmean(g>g0+1e-9)*100:.0f}%, worse {np.nanmean(g<g0-1e-9)*100:.0f}%, max {np.nanmax(g)*100:.0f}%)"
    print(row)
