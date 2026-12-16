import pandas as pd,numpy as np,itertools
from trade import *
g=pd.read_pickle('grid.pkl').sort_values(['symbol','date','bar']).reset_index(drop=True)
rth=((g.mins>=575)&(g.mins<955)&g.obs).values
imb=g.l1_imb.fillna(0).values; sp=g.spread_bps.values
rng=np.random.default_rng(7)
rows=[]
for (lo,hi),thr,H,ex,rule in itertools.product([(50,100),(100,200),(200,2000),(100,2000)],[0.6,0.8,0.9],[5,15,30],['taker','passive'],['through','midthru']):
    sig=rth&(np.abs(imb)>=thr)&(sp>=lo)&(sp<hi)
    for name,d,lo_only in [('imb',np.sign(imb),False),('imb_long',np.sign(imb),True),('reverse',-np.sign(imb),False),('random',rng.choice([-1.,1.],len(g)),False)]:
        T=run(g,sig,d,mode='passive',fillrule=rule,H=H,W=5,exitmode=ex,long_only=lo_only)
        rows.append(dict(band=f'{lo}-{hi}',thr=thr,H=H,exit=ex,rule=rule,side=name,**summ(T)))
R=pd.DataFrame(rows); R.to_csv('a3.csv',index=False)
pd.set_option('display.width',250); pd.set_option('display.max_rows',500)
print(len(R))
print(R[R.side=='imb'].sort_values('net_bps',ascending=False).head(25).to_string())
print(R.groupby(['rule','exit','side'])[['net_bps','gross_bps','fill','n']].mean().round(1))
print(R[(R.band=='100-2000')&(R.exit=='passive')&(R.H==15)].sort_values(['rule','thr','side']).to_string())
