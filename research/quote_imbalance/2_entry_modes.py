import pandas as pd,numpy as np,itertools,json
from trade import *
g=pd.read_pickle('grid.pkl').sort_values(['symbol','date','bar']).reset_index(drop=True)
rth=(g.mins>=575)&(g.mins<955)&g.obs   # skip first 5 and last 5 minutes
imb=g.l1_imb.fillna(0).values
sp=g.spread_bps.values
bands={'<5':(0,5),'5-20':(5,20),'20-50':(20,50),'50-100':(50,100),'100+':(100,2000)}
rows=[]
for thr,(bn,(lo,hi)),mode,H in itertools.product([0.6,0.8,0.9],bands.items(),['taker','touch','through'],[1,5,15]):
    sig=(rth&(np.abs(imb)>=thr)&(sp>=lo)&(sp<hi)).values
    d=np.sign(imb)
    for ex in (['taker'] if mode=='taker' else ['taker','passive']):
        T=run(g,sig,d,mode='taker' if mode=='taker' else 'passive',fillrule=mode if mode!='taker' else 'through',H=H,W=5,exitmode=ex)
        r=dict(thr=thr,band=bn,entry=mode,exit=ex,H=H,**summ(T)); rows.append(r)
R=pd.DataFrame(rows); R.to_csv('a2.csv',index=False)
pd.set_option('display.width',250); pd.set_option('display.max_rows',500)
print(len(R),'trials')
print(R.sort_values('net_bps',ascending=False).head(30).to_string())
