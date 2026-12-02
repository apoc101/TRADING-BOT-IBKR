"""Rulebook v1 daily score (at the previous close) and its seven parts for each trade in the 60-day log."""
import pickle, warnings, numpy as np, pandas as pd, yfinance as yf
from tradebot.config import load_rulebook
from tradebot.data import yahoo
from tradebot.scoring.engine import build_panel
warnings.filterwarnings('ignore'); pd.set_option('display.width',250); pd.set_option('display.max_rows',100)
rules=load_rulebook(); d=pickle.load(open('data/cache/daily.pkl','rb'))
t=pd.read_csv('data/cache/intraday_account_trades.csv')
missing=[s for s in t.symbol.unique() if s not in d['Close'].columns]
if missing:
    x=yf.download(missing,start='2014-01-01',auto_adjust=True,progress=False,group_by='column')
    for f in yahoo.FIELDS:
        part=x[f]; part.index=pd.to_datetime(part.index).tz_localize(None); d[f]=pd.concat([d[f],part],axis=1)
p=build_panel(d,rules)
C=p.close; gain=(C/C.shift(63)-1+C/C.shift(126)-1)/2
rows=[]
for r in t.itertuples():
    s=C.index.get_loc(pd.Timestamp(r.date))-1; sym=r.symbol
    pts={k:float(v[sym].iloc[s]) for k,v in p.checks.items()}
    g=gain.iloc[s]; pool=g[p.eligible.iloc[s]].dropna(); pct=(pool<g[sym]).mean()
    pts['relative_strength']=15.0 if pct>=2/3 else 0.0
    kind={0:'none',1:'dip',2:'breakout'}[int(p.setup_kind[sym].iloc[s])]
    rows.append(dict(n=r.Index+1,date=r.date,symbol=sym,score=int(sum(pts.values())),**{k:int(v) for k,v in pts.items()},setup_kind=kind,in_sp500=bool(p.eligible[sym].iloc[s]),ret=r.ret,pnl=r.pnl))
s=pd.DataFrame(rows); s.to_csv('data/cache/intraday_account_scores.csv',index=False); print(s.to_string(index=False))
print(s.groupby(pd.cut(s.score,[0,49,59,69,100])).agg(n=('ret','size'),avg=('ret','mean'),pnl=('pnl','sum')).round(2))
print(s[[c for c in s.columns if c in p.checks]].mean().round(1))
for k in p.checks: print(k, s.groupby(s[k]).agg(n=('ret','size'),avg=('ret','mean')).round(2).to_dict())
