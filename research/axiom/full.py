import pandas as pd, datetime as dt, numpy as np
from engine import *
df=pd.read_pickle('qqq_rth.pkl')
t,n=run(df); t.to_csv('trades_qqq_full.csv',index=False)
pd.set_option('display.width',250); pd.set_option('display.precision',3)
t['oos']=t.date<dt.date(2024,11,25); t['year']=pd.to_datetime(t.date).dt.year
def tab(s):
    p=s.pnl; g=s.gross_pct; sl=s.slip_pct
    return pd.Series(dict(trades=len(s),win=(p>0).mean()*100,pnl=p.sum(),pf=p[p>0].sum()/-p[p<0].sum(),
      gross_pct=g.mean(),slip_pct=sl.mean(),t=sl.mean()/sl.std()*np.sqrt(len(s)),avg_risk_pct=(s.risk/s.entry*100).mean(),hold=(s.exit_bar-s.entry_bar+1).mean()*5))
print(n,'sessions')
print('ALL 2016-2026'); print(t.groupby('strategy',sort=False).apply(tab).to_string())
print('OUT OF SAMPLE (Jan 2016 - 22 Nov 2024)'); print(t[t.oos].groupby('strategy',sort=False).apply(tab).to_string())
print('AXIOM window'); print(t[~t.oos].groupby('strategy',sort=False).apply(tab).to_string())
print('mean slip_pct by year'); print(t.pivot_table(index='strategy',columns='year',values='slip_pct',aggfunc='mean',sort=False).round(3).to_string())
print('long/short slip_pct OOS'); print(t[t.oos].pivot_table(index='strategy',columns='dir',values='slip_pct',aggfunc=['mean','count'],sort=False).round(3).to_string())
