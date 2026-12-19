import sys; sys.path.insert(0,__import__('os').path.dirname(__file__))
import pandas as pd, numpy as np
from sim import fee
g=pd.read_pickle('/tmp/of/work/feat.pkl')
g=g[~g.is_etf]
pm=g[(g.tod>=480)&(g.tod<569)]
f=pm.groupby(['date','symbol']).agg(pm_imb=('l1_imb','mean'),pm_rows=('l1_imb','size'),pm_vol=('volume','sum'),pm_last=('mid','last'),pm_spr=('spread_bps','median'),gap=('seg_gap','max'))
f=f[f.pm_rows>=30]
rth=g[(g.tod>=570)&(g.tod<960)].set_index(['date','symbol','tod'])
def px(d,s,t,col='mid'):
    try: return rth.loc[(d,s,t),col]
    except KeyError: return np.nan
rows=[]
for (d,s),r in f.iterrows():
    e=px(d,s,571); se=px(d,s,571,'spread_bps')
    for X,lab in ((600,'10:00'),(630,'10:30'),(660,'11:00'),(955,'15:55')):
        x=px(d,s,X); sx=px(d,s,X,'spread_bps')
        if not np.isfinite(e*x*se*sx): continue
        ent=e*(1+se/2e4); ex=x*(1-sx/2e4)
        rows.append(dict(date=d,symbol=s,exit=lab,pm_imb=r.pm_imb,gap=r.gap,spr=se,gross=np.log(x/e),net=ex/ent-1-2*fee(ent)))
R=pd.DataFrame(rows)
R=R[R.spr<=200]
for sub,m in (('all',R.spr<=200),('gap names',R.gap)):
    Q=R[m].copy()
    Q['tercile']=Q.groupby(['exit']).pm_imb.transform(lambda x: pd.qcut(x,3,labels=['seller-lean','middle','buyer-lean']))
    print('\n',sub); print(Q.groupby(['exit','tercile'],observed=True).agg(n=('net','size'),gross=('gross',lambda x: x.mean()*100),net=('net',lambda x: x.mean()*100),days=('date','nunique')).round(2).to_string())
    print('corr pm_imb vs gross', Q.groupby('exit').apply(lambda x: x.pm_imb.corr(x.gross)).round(3).to_dict())
    # per-day sign of buyer minus seller at 10:30
    q=Q[Q.exit=='10:30']; dd=q.groupby(['date','tercile'],observed=True).gross.mean().unstack()
    print((dd['buyer-lean']-dd['seller-lean']).round(4).to_dict())
