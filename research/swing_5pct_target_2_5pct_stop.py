"""Scored swing trades with a fixed +5% target and -2.5% stop: the last 60 days as an account, and 10 years of every possible trade."""
import copy, pickle, warnings, numpy as np, pandas as pd
from tradebot.config import load_rulebook
from tradebot.scoring.engine import build_panel
from tradebot.backtest import outcomes, metrics
from tradebot.backtest.simulate import simulate, Settings
from tradebot.backtest.run import random_runs, percentile
warnings.filterwarnings('ignore'); pd.set_option('display.width',250); pd.set_option('display.max_rows',100)
rules=load_rulebook(); d=pickle.load(open('data/cache/daily.pkl','rb'))
r2=copy.deepcopy(rules); r2['exits'].update(target_pct=5,stop_pct=2.5,breakeven_after_atr=None)
p=build_panel(d,rules)
for label,r in [('rulebook exits',rules),('+5% / -2.5%',r2)]:
    out=outcomes.compute(p,r)
    # the 60 days, as an account (sizing still assumes the rulebook stop distance for risk; the cap of a quarter or half of the account binds)
    st=Settings(start='2026-08-31',allow_leveraged=False,allow_inverse=False)
    res=simulate(p,out,r,st); s=metrics.summarise(res); rnd=random_runs(p,out,r,st,res,200)
    print('\n##',label,'60 days:',{k:s[k] for k in ['trades','end','total_return_pct','win_rate_pct','avg_trade_pct','profit_factor','max_drawdown_pct']},res.trades.reason.value_counts().to_dict())
    print('random mean ret %.1f%% avg %.2f%%'%(rnd.total_return_pct.mean(),rnd.avg_trade_pct.mean()),{k:percentile(s[k],rnd[k]) for k in ['avg_trade_pct','total_return_pct']})
    if r is r2:
        t=res.trades; print(t.assign(ret=(t.ret*100).round(1),pnl=t.pnl.round(2),entry=t.entry.round(2),exit=t.exit.round(2),score=t.score.astype(int))[['symbol','entry_date','exit_date','entry','exit','days','reason','pnl','ret','score']].to_string())
        print(t.groupby('reason').pnl.agg(['size','sum']).round(2))
    # ten years to 2025-11-21, every possible trade
    dates=p.close.index; a=np.searchsorted(dates,pd.Timestamp('2015-11-23')); b=np.searchsorted(dates,pd.Timestamp('2025-11-21'))
    ok=p.eligible.to_numpy()&out.valid&~p.is_lse.to_numpy()[None,:]; ok[:a]=False; ok[b-10:]=False
    sc=p.score.to_numpy(); weak=p.weak_market.to_numpy()[:,None]; sig=ok&np.where(weak,sc>=80,sc>=70); R=out.gross_return-0.0032
    for who,m in [('signals',sig),('any stock any day',ok)]:
        x=R[m]; print(f"10y {who:18s} n={m.sum():8d} target {np.mean(out.reason[m]==2)*100:4.1f}% stop {np.mean(out.reason[m]==0)*100:4.1f}% win {np.mean(x>0)*100:4.1f}% avgwin {x[x>0].mean()*100:5.2f}% avgloss {x[x<=0].mean()*100:5.2f}% avg {x.mean()*100:6.3f}% PF {x[x>0].sum()/-x[x<=0].sum():.2f}")
