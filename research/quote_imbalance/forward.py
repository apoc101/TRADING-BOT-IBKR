import sys,json,numpy as np,pandas as pd
from trade import run,summ
from frozen import CANDS
g=pd.read_pickle('feat.pkl'); sp=g.spread_bps.values
base=((g.mins>=575)&g.obs).values; design=(g.date<='2026-12-11').values
rth=(g.mins>=570)&(g.mins<960); g['m']=g.mid.where(rth); gb=g.groupby(['symbol','date'],sort=False)
dh=gb.m.transform(lambda x: x.expanding(20).max().shift(1)); prev=gb.m.shift(1); dhp=dh.shift(1).where(g.symbol==g.symbol.shift(1))
brk=((g.m>dh)&(prev<=dhp)).fillna(False)
g['dayhi_break']=brk.astype(float); g['dayhi_break_vol']=(brk&(g.volsurge>=2)).astype(float)
FIXED={'C6':1.0,'C7':1.0}
thr=json.load(open('thresholds.json')) if len(sys.argv)>1 else {}
out=[]
for c in CANDS:
    x=g[c['feat']].values
    if c['id'] in FIXED: thr[c['id']]=FIXED[c['id']]
    if c['id'] not in thr:
        lo,hi=np.quantile(x[design&base&(sp<150)&np.isfinite(x)],[.1,.9]); thr[c['id']]=float(hi if c['tail']=='high' else lo)
    t=thr[c['id']]; tm=x>=t if c['tail']=='high' else x<=t
    sig=base&tm&g[c['seg']].values&(sp>=c['band'][0])&(sp<c['band'][1])&(g.mins.values<955-c['H'])
    T=run(g,sig,np.full(len(g),float(c['side'])),H=c['H']); F=T[T.filled==1]
    for lab,m in (('seen 9-15 Dec',F.date<='2026-12-15'),('fresh',F.date>'2026-12-15')):
        out.append(dict(id=c['id'],desc=c['desc'],period=lab,**summ(F[m].assign(filled=1)) if m.sum() else dict(n=0)))
json.dump(thr,open('thresholds.json','w'),indent=1)
print(pd.DataFrame(out).to_string())
