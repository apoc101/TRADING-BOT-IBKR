"""Assign one matched random control per first-of-day treatment signal: same date, same signal bar, same side,
another eligible stock in the same price tercile and liquidity (20-day volume) tercile that day. Seeded."""
import glob, os, numpy as np, pandas as pd
sig=[];day=[]
for f in sorted(glob.glob('p1/*.pkl')):
    s,d=pd.read_pickle(f); sym=os.path.basename(f)[:-4]
    if s is None: continue
    s['sym']=sym; d['sym']=sym; sig.append(s); day.append(d)
sig=pd.concat(sig,ignore_index=True); day=pd.concat(day,ignore_index=True)
day=day[day.elig].copy()
day['pb']=day.groupby('date').prevc.transform(lambda x: pd.qcut(x.rank(method='first'),3,labels=False))
day['lb']=day.groupby('date').adv.transform(lambda x: pd.qcut(x.rank(method='first'),3,labels=False))
sig.to_pickle('signals.pkl')
print(sig.groupby('k').size(), sig.groupby('k').apply(lambda s: s.groupby(['sym','date']).ngroups))
first=sig.sort_values('bar').groupby(['k','sym','date'],as_index=False).first()
first=first.merge(day[['sym','date','pb','lb']],on=['sym','date'])
pool={g:x.sym.to_numpy() for g,x in day.groupby(['date','pb','lb'])}
rng=np.random.default_rng(20261201); ctrl=[]
for r in first.itertuples():
    p=pool[(r.date,r.pb,r.lb)]; p=p[p!=r.sym]
    if len(p)==0: ctrl.append(None); continue
    ctrl.append(p[rng.integers(len(p))])
first['ctrl']=ctrl
first.to_pickle('first_with_controls.pkl')
print(len(first), first.ctrl.isna().sum())
