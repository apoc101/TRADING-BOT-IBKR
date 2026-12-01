import glob, numpy as np, pandas as pd, math
pd.set_option('display.width',250); pd.set_option('display.precision',3)
HS=0.025          # assumed half-spread, % of price (0.05% round trip; AXIOM's own max is 0.15%)
SLIP=0.01         # extra slippage, $ per share per side
GBP=400*1.30      # James's trade, USD
res=pd.concat([pd.read_pickle(f) for f in glob.glob('p2/*.pkl') if pd.read_pickle(f) is not None],ignore_index=True)
res=res[res.valid==1]
fc=pd.read_pickle('first_with_controls.pkl')
key=['sym','date','bar','side']
T=fc.merge(res,on=key,how='inner')
C=fc.rename(columns={'sym':'tsym','ctrl':'sym'}).merge(res,on=key,how='inner')
C['sym'],C['ctrl']=C['tsym'],C['sym']
def james_after(df,m):
    legs=df[f'legs{m}']
    return df[f'gross{m}']-2*HS-2*SLIP/df.entry*100-(1+legs)*0.37/GBP*100
MODES={0:'fixed',1:'adaptive',2:'half-off + runner'}
rows=[]
for k in (3,4,5):
    t=T[T.k==k]; c=C[C.k==k]
    for m in range(3):
        dt=t.groupby('date')[f'gross{m}'].mean(); dc=c.groupby('date')[f'gross{m}'].mean()
        dd=(dt-dc).dropna()
        rows.append(dict(score=f'{k}/5',exit=MODES[m],trades=len(t),before=t[f'gross{m}'].mean(),
          t_days=dt.mean()/dt.std()*math.sqrt(len(dt)),control_before=c[f'gross{m}'].mean(),
          diff=dd.mean(),diff_t=dd.mean()/dd.std()*math.sqrt(len(dd)),after_spread=t[f'gross{m}'].mean()-2*HS,
          after_james=james_after(t,m).mean(),ctrl_after_james=james_after(c,m).mean(),win_after=(james_after(t,m)>0).mean()*100,
          risk_pct=(t.R/t.entry*100).mean()))
tab=pd.DataFrame(rows); print(tab.to_string()); tab.to_csv('trade_level.csv',index=False)
T['year']=T.date//10000
print(T[T.k==3].pivot_table(index='year',values=['gross0','gross1','gross2'],aggfunc='mean').round(3).to_string())
print(T[T.k==3].groupby('side')[['gross0','gross1','gross2']].mean().round(3))
print(T[T.k==3].groupby(pd.cut(T[T.k==3].bar,[13,24,36,48,60,76]))[['gross0']].agg(['mean','size']).round(3))
T.to_pickle('T.pkl'); C.to_pickle('C.pkl')
