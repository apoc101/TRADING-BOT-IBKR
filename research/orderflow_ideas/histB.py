import sys; sys.path.insert(0,__import__('os').path.dirname(__file__))
import pandas as pd, numpy as np, glob, json
from sim import fee
z=np.load('/mnt/project-files/backtesting-data/raw-alpaca-bars/5min/SPY.npz')
spy=pd.DataFrame({k:z[k] for k in z.files}); spy=spy[spy.date>=20260429]
spy['tod']=570+spy.bar*5   # bar 0 = 9:30 start? check: 78 bars/day -> RTH 5-min
spy['ret15']=np.log(spy.c).groupby(spy.date).diff(3)
SB=json.load(open('/tmp/of/data/spread_bands.json'))
cell={(c['part'],c['price_band'],c['dollar_vol_band']):c['spread_bps_median'] for c in SB['cells'] if c['name_days']>=5}
def pband(p): return '1-2' if p<2 else '2-5' if p<5 else '5-10' if p<10 else '10-20' if p<20 else '20-50' if p<50 else '50+'
def vband(v): return '100m+' if v>=1e8 else '20-100m' if v>=2e7 else '5-20m'
rows=[]
for f in sorted(glob.glob('/mnt/project-files/intraday-risers/news_liquid_1min/*.parquet')):
    day=int(f.split('/')[-1][:10].replace('-',''))
    s=spy[spy.date==day]
    if s.empty: continue
    d=pd.read_parquet(f); d['tod']=(d.t.dt.tz_convert('America/New_York').dt.hour*60+d.t.dt.tz_convert('America/New_York').dt.minute)
    W=d.pivot_table(index='tod',columns='symbol',values='c'); O=d.pivot_table(index='tod',columns='symbol',values='o')
    dv=(d.c*d.v).groupby(d.symbol).sum(); px0=d.groupby('symbol').o.first()
    spr=pd.Series({k:cell.get(('mid',pband(px0[k]),vband(dv[k])),15.0) for k in W.columns})
    # signal times: end of 5-min bar k at tod 570+5(k+1); SPY ret15 known then
    s=s.assign(t_end=s.tod+5)
    for _,r in s[(s.ret15<=-0.0025)&(s.t_end>=585)&(s.t_end<=900)].iterrows():
        te=int(r.t_end)
        if te-1 not in W.index or te-16 not in W.index: continue
        r15=np.log(W.loc[te-1]/W.loc[te-16])-r.ret15
        for H in (30,60):
            if te+H-1 not in W.index or te not in O.index: continue
            ent=O.loc[te]; ex=W.loc[te+H-1]
            g=np.log(ex/ent)
            rows.append(pd.DataFrame({'date':day,'te':te,'H':H,'spy15':r.ret15,'rel15':r15,'gross':g,'spr':spr,'px':ent}).rename_axis('symbol').reset_index().dropna())
R=pd.concat(rows,ignore_index=True)
R['net']=np.exp(R.gross)*(1-R.spr/2e4)/(1+R.spr/2e4)-1-2*fee(R.px)
R=R[R.px>=5]
# one entry per stock per day per H (first flush signal) to avoid overlap
R=R.sort_values('te').groupby(['date','symbol' if 'symbol' in R else R.index.name or 'symbol','H'],as_index=False).first() if False else R
R.to_pickle('/tmp/of/work/histB.pkl'); print(len(R), R.date.nunique())
