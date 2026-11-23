import pickle, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore'); pd.set_option('display.width',230); pd.set_option('display.max_rows',200)
from tradebot.data import yahoo
P=pickle.load(open('data/cache/intraday15.pkl','rb')); d=P['data']; AI=[s for s in P['ai'] if s in d['Close'].columns]
O,H,L,C,V=(d[f].tz_convert('America/New_York') for f in yahoo.FIELDS)
day=pd.Series(C.index.date,index=C.index); days=sorted(set(day)); print('days',len(days),days[0],days[-1])
bar=C.groupby(day.values).cumcount()  # bar number within the day
# coverage
ok=[c for c in C.columns if C[c].notna().mean()>0.97]; print('symbols with full data',len(ok),'AI',len([s for s in AI if s in ok]))
O,H,L,C,V=O[ok],H[ok],L[ok],C[ok],V[ok].fillna(0)
C=C.groupby(day.values).ffill(); 
tp=(H+L+C)/3
vwap=(tp*V).groupby(day.values).cumsum()/V.groupby(day.values).cumsum().replace(0,np.nan)
dH=H.groupby(day.values).max(); dL=L.groupby(day.values).min(); dC=C.groupby(day.values).last(); dO=O.groupby(day.values).first()
adr=((dH-dL)/dC).rolling(10).mean().shift(1)            # average daily range over the previous 10 days
adr_b=adr.reindex(day.values); adr_b.index=C.index
dolvol=(dC*V.groupby(day.values).sum()).rolling(10).mean().shift(1).reindex(day.values); dolvol.index=C.index
stretch=(C-vwap)/vwap/adr_b
sec=yahoo.sectors()['GICS Sector']
group=pd.Series({c:('AI infrastructure' if c in AI else sec.get(c,'ETF')) for c in ok})
# AI basket and sell-off window
ai_idx=(dC[[s for s in AI if s in ok]].pct_change().mean(axis=1)+1).cumprod(); spy=dC['SPY']/dC['SPY'].iloc[0]
peak=ai_idx.idxmax(); trough=ai_idx.loc[peak:].idxmin()
print('AI basket: peak',peak,'trough',trough,'fall %.1f%%'%((ai_idx[trough]/ai_idx[peak]-1)*100),'SPY over same %.1f%%'%((spy[trough]/spy[peak]-1)*100), 'AI basket whole window %.1f%%'%((ai_idx.iloc[-1]-1)*100))
print('avg daily range by group:'); print((adr.iloc[-1].groupby(group).median()*100).round(2).to_string())
pickle.dump(dict(O=O,H=H,L=L,C=C,V=V,vwap=vwap,adr_b=adr_b,stretch=stretch,group=group,day=day,bar=bar,peak=peak,trough=trough,AI=AI,dolvol=dolvol,adr=adr),open('data/cache/intra.pkl','wb'))
