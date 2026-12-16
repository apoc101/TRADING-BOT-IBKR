import pandas as pd,numpy as np,itertools
from trade import *
g=pd.read_pickle('grid.pkl').sort_values(['symbol','date','bar']).reset_index(drop=True)
rth=((g.mins>=575)&(g.mins<955)&g.obs).values
imb=g.l1_imb.fillna(0).values; sp=g.spread_bps.values; d=np.sign(imb)
filters={'none':np.ones(len(g),bool),
 'depth_agree':(np.sign(g.depth_imb5.fillna(0).values)==d)&(np.abs(g.depth_imb5.fillna(0).values)>=0.2),
 'trade_agree':(np.sign(g.trade_imb.fillna(0).values)==d)&(np.abs(g.trade_imb.fillna(0).values)>=0.2),
 'ofi_agree':(np.sign(g.ofi_norm.fillna(0).values)==d)&(g.ofi_norm.notna().values),
 'persist2':(np.sign(g.l1_imb_prev.fillna(0).values)==d)&(np.abs(g.l1_imb_prev.fillna(0).values)>=0.6),
 'spread_wide':(sp>=1.5*g.spr_med15.fillna(np.inf).values),
 'spread_tight':(sp<=0.8*g.spr_med15.fillna(0).values),
 'open_hour':(g.mins<630).values,'midday':((g.mins>=630)&(g.mins<900)).values,'last_hour':(g.mins>=900).values,
 'busy':(g.l1_updates.fillna(0).values>=100)}
bands={'<5':(0,5),'5-20':(5,20),'20-50':(20,50),'50-100':(50,100),'100+':(100,2000)}
rows=[]
for (bn,(lo,hi)),thr,H,(fn,fm),lo_only in itertools.product(bands.items(),[0.6,0.8,0.9],[1,5,15,30,60],filters.items(),[False,True]):
    sig=rth&(np.abs(imb)>=thr)&(sp>=lo)&(sp<hi)&fm
    if sig.sum()<20: 
        rows.append(dict(band=bn,thr=thr,H=H,filt=fn,long_only=lo_only,sig=int(sig.sum()),n=0)); continue
    for stake in (600,):
        T=run(g,sig,d,mode='taker',H=H,stake=stake,long_only=lo_only)
        F=T[T.filled==1]
        r=dict(band=bn,thr=thr,H=H,filt=fn,long_only=lo_only,**summ(T))
        if len(F):
            # fee-free net (spread only) to show big-stake limit, and split design/test
            r['gross_after_spread_bps']=round(F.gross.mean()*1e4,1)
            des=F[F.date<='2026-12-11']; tst=F[F.date>'2026-12-11']
            r['design_net']=round(des.net.mean()*1e4,1) if len(des) else np.nan; r['design_n']=len(des)
            r['test_net']=round(tst.net.mean()*1e4,1) if len(tst) else np.nan; r['test_n']=len(tst)
        rows.append(r)
R=pd.DataFrame(rows); R.to_csv('a4.csv',index=False)
pd.set_option('display.width',250); pd.set_option('display.max_rows',500)
V=R[R.n>=30]
print(len(R),'trials;',len(V),'with 30+ trades;',(V.net_bps>0).sum(),'net positive;',(V.gross_after_spread_bps>0).sum(),'positive after spread before fees')
print(V.sort_values('net_bps',ascending=False).head(15).to_string())
print(V.sort_values('gross_after_spread_bps',ascending=False).head(10).to_string())
# pick best on design with >=30 design trades, show test
D=V[V.design_n>=30].sort_values('design_net',ascending=False).head(10); print(D.to_string())
print(V.groupby('band')[['gross_after_spread_bps','net_bps']].agg(['median','max']))
print(V.groupby('filt')[['gross_after_spread_bps','net_bps']].median())
