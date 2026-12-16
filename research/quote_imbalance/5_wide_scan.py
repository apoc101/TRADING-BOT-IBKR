import pandas as pd,numpy as np,itertools
from trade import *
g=pd.read_pickle('feat.pkl')
feats=['ret_5','ret_15','ret_60','ret_open','rel_15','rel_60','imb5','depth5','depth10_5','ofi5','timb5','block5','volsurge','speedrel','sprrel']
segs=['seg_all','seg_news','seg_gap','seg_gain','seg_lose','seg_earn']
bands={'<50':(0,50),'50-150':(50,150)}
sp=g.spread_bps.values; design=(g.date<='2026-12-11').values
base=((g.mins>=575)&g.obs).values
rows=[]
for f in feats:
    x=g[f].values
    ref=x[design&base&(sp<150)&np.isfinite(x)]
    lo,hi=np.quantile(ref,[.1,.9])
    for tail,tm in (('high',x>=hi),('low',x<=lo)):
        for seg,(bn,(blo,bhi)),H,d in itertools.product(segs,bands.items(),[15,30,60],[1,-1]):
            sig=base&tm&g[seg].values&(sp>=blo)&(sp<bhi)&(g.mins.values<955-H)
            if sig.sum()<30: rows.append(dict(feat=f,tail=tail,seg=seg,band=bn,H=H,side=d,n=0)); continue
            T=run(g,sig,np.full(len(g),float(d)),mode='taker',H=H)
            F=T[T.filled==1]; r=dict(feat=f,tail=tail,seg=seg,band=bn,H=H,side=d,**summ(T))
            des=F[F.date<='2026-12-11']; tst=F[F.date>'2026-12-11']
            r.update(design_net=des.net.mean()*1e4,design_n=len(des),test_net=tst.net.mean()*1e4,test_n=len(tst),names=F.symbol.nunique(),
                     top_name_share=F.groupby('symbol').net.sum().abs().max()/max(F.net.abs().sum(),1e-9))
            rows.append(r)
R=pd.DataFrame(rows); R.to_csv('a5.csv',index=False)
pd.set_option('display.width',280); pd.set_option('display.max_rows',500)
V=R[R.n>=40]
print(len(R),'trials',len(V),'with 40+',(V.net_bps>0).sum(),'net positive; long',((V.net_bps>0)&(V.side==1)).sum())
ok=V[(V.design_net>0)&(V.test_net>0)&(V.design_n>=15)&(V.test_n>=15)]
print(len(ok),'positive on both halves')
print(ok.sort_values('t',ascending=False).head(40).round(2).to_string())
