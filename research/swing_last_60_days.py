"""Rulebook v1 swing rules (scored, held up to 10 days) on a £1,000 account over the same 60 days as the intraday log.
Note: this window sits inside the last 12 months that the history test keeps hidden."""
import pickle, warnings, numpy as np, pandas as pd
from dataclasses import replace
from tradebot.config import load_rulebook
from tradebot.scoring.engine import build_panel
from tradebot.backtest import outcomes, metrics
from tradebot.backtest.simulate import simulate, Settings
from tradebot.backtest.run import random_runs, percentile
warnings.filterwarnings('ignore'); pd.set_option('display.width',250); pd.set_option('display.max_rows',100)
rules=load_rulebook(); d=pickle.load(open('data/cache/daily.pkl','rb'))
AI=pickle.load(open('data/cache/intraday15.pkl','rb'))['ai']
p=build_panel(d,rules); out=outcomes.compute(p,rules)
base=Settings(start='2026-08-31',allow_leveraged=False,allow_inverse=False)
def go(panel,label):
    res=simulate(panel,out,rules,base); s=metrics.summarise(res); print('\n##',label,s, res.trades.reason.value_counts().to_dict(), res.stop_events, res.pause_events, res.skipped)
    rnd=random_runs(panel,out,rules,base,res,200); print('random: mean ret %.1f%%, avg trade %.2f%%; strategy better than'%(rnd.total_return_pct.mean(),rnd.avg_trade_pct.mean()),{k:percentile(s[k],rnd[k]) for k in ['avg_trade_pct','total_return_pct']})
    return res
res=go(p,'whole list')
t=res.trades.copy(); rows=[]
for r in t.itertuples():
    s=p.close.index.get_loc(r.entry_date)-1
    pts={k:int(v[r.symbol].iloc[s]) for k,v in p.checks.items()}
    rows.append(dict(symbol=r.symbol,buy=r.entry_date.date(),sell=r.exit_date.date(),entry=round(r.entry,2),exit=round(r.exit,2),size=round(r.value),days=r.days,reason=r.reason,pnl=round(r.pnl,2),ret=round(r.ret*100,1),score=int(r.score),**pts,kind={0:'none',1:'dip',2:'breakout'}[r.setup],weak=r.weak,ai=r.symbol in AI))
L=pd.DataFrame(rows); L.to_csv('data/cache/swing60_trades.csv',index=False); print(L.to_string())
eq=res.equity.dropna(); print(eq.resample('W-FRI').last().round(0).to_string()); print('weak market days',int(p.weak_market.loc['2026-08-31':].sum()),'of',len(eq))
spy=d['Close']['SPY'].loc['2026-08-28':]; print('SPY %.1f%%'%((spy.iloc[-1]/spy.iloc[0]-1)*100))
# AI-only variant
import copy
p2=copy.copy(p); el=p.eligible.copy(); el.loc[:, [c for c in el.columns if c not in AI]]=False; p2.eligible=el; p2.score=p.score.where(el)
go(p2,'AI infrastructure names only')
