"""One £1,000 cash account trading the discussed intraday rules over the 60 days of 15-minute prices.

Rules: AI infrastructure names only. Between 10:30 and 15:00 New York, when a stock closes a bar at
least 0.3 of its average daily range below the session VWAP and the S&P 500 is not itself falling
(SPY no more than 0.15 of its range below its own VWAP), buy at the next bar's open. Sell at +2.5%,
at -2.5%, or at 15:45. Rulebook caps on positions and new trades per day, settled cash only,
bad-week / pause / stop limits, IBKR tiered fees.
"""
import pickle, sys, numpy as np, pandas as pd, warnings
from tradebot.config import load_rulebook, risk_tier
from tradebot.backtest.simulate import Costs
warnings.filterwarnings('ignore'); pd.set_option('display.width',250); pd.set_option('display.max_rows',300)
rules=load_rulebook(); costs=Costs()
X=pickle.load(open('data/cache/intra.pkl','rb')); O,H,L,C,vwap,adr_b,S,group=[X[k] for k in 'O H L C vwap adr_b stretch group'.split()]
Y=pickle.load(open('data/cache/intra2.pkl','rb')); dnum,udays=Y['dnum'],Y['udays']
THR,MKT,TP,SL,FX=0.3,-0.15,0.025,0.025,1.27
ai=[s for s in C.columns if group[s]=='AI infrastructure' and s not in rules['universe']['excluded_symbols']]
spy=S['SPY'].to_numpy(); idx_uk=C.index.tz_convert('Europe/London')
On,Hn,Ln,Cn,Vw,Sn=[x[ai].to_numpy(float) for x in (O,H,L,C,vwap,S)]
r=rules['risk']; start=1000*FX
settled=start; unsettled=0.0; peak=pause_peak=start; week_start=start; week=None
pause_until=-1; half_until=-1; off=False; bad_week=False
trades=[]; curve=[]; notes=[]
for di in range(len(udays)):
    idx=np.where(dnum==di)[0]
    if not np.isfinite(Sn[idx]).any(): continue
    settled+=unsettled; unsettled=0.0; eq0=settled
    wk=pd.Timestamp(udays[di]).isocalendar()[:2]
    if wk!=week: week, week_start, bad_week = wk, eq0, False
    tier=risk_tier(rules, eq0/FX); open_pos={}; new_today=0; traded=set()
    blocked=off or di<pause_until or bad_week
    mult=0.5 if di<half_until else 1.0
    for b in range(len(idx)):
        t=idx[b]
        # exits first, on this bar
        for j,p in list(open_pos.items()):
            px=None
            if b==len(idx)-1: px,why=On[t,j]*(1-costs.us_slippage),'end of day'
            elif Ln[t,j]<=p['stop']: px,why=(p['stop'] if t==p['t'] else min(p['stop'],On[t,j]))*(1-costs.us_slippage),'stop'
            elif Hn[t,j]>=p['target']: px,why=(p['target'] if t==p['t'] else max(p['target'],On[t,j])),'target'
            if px is None: continue
            value=p['shares']*px; fee=costs.commission(value,p['shares'],False,True); unsettled+=value-fee
            pnl=value-fee-p['cost']
            trades.append(dict(date=udays[di],symbol=ai[j],buy_uk=idx_uk[p['t']].strftime('%H:%M'),sell_uk=idx_uk[t].strftime('%H:%M') if why!='end of day' else idx_uk[t].strftime('%H:%M'),
                               entry=p['fill'],exit=px,size=p['cost'],pnl=pnl,ret=pnl/p['cost']*100,why_out=why,below_vwap_pct=p['gap'],stretch=p['s'],spy=p['spy'],day_move=p['daymove'],account=None))
            del open_pos[j]
        # entries: signal on the previous bar's close, buy at this bar's open
        if b==0 or b==len(idx)-1 or blocked: continue
        sb=idx[b-1]
        if not (4<=b-1+1 and b<=22): continue          # buys from 10:30 to 15:00 New York
        if not (spy[sb]>MKT): continue
        cand=[j for j in np.argsort(Sn[sb]) if Sn[sb,j]<=-THR and j not in traded and j not in open_pos and np.isfinite(On[t,j])]
        for j in cand:
            if len(open_pos)>=tier['max_positions'] or new_today>=tier['max_new_per_day']: break
            fill=On[t,j]*(1+costs.us_slippage)
            value=min(r['risk_per_trade_pct']/100*eq0/SL, eq0/tier['max_positions'])*mult
            value=min(value, settled-1)
            if value<40: break
            shares=value/fill; fee=costs.commission(value,shares,False,False)
            if TP*value < rules['gates']['cost_check_min_multiple']*(2*fee+2*costs.us_slippage*value): continue
            settled-=value+fee
            open_pos[j]=dict(shares=shares,fill=fill,cost=value+fee,t=t,target=fill*(1+TP),stop=fill*(1-SL),gap=(Cn[sb,j]/Vw[sb,j]-1)*100,s=Sn[sb,j],spy=spy[sb],daymove=(Cn[sb,j]/On[idx[0],j]-1)*100)
            traded.add(j); new_today+=1
    eq=settled+unsettled
    for tr in trades:
        if tr['account'] is None: tr['account']=eq
    curve.append((udays[di],eq))
    peak,pause_peak=max(peak,eq),max(pause_peak,eq)
    if not off and eq<=peak*(1-r['stop_drawdown_pct']/100): off=True; notes.append((udays[di],'Stop level: down 15% from the high, bot switched off'))
    elif not off and di>=pause_until and eq<=pause_peak*(1-r['pause_drawdown_pct']/100):
        pause_until=di+1+r['pause_days']; half_until=pause_until+10; pause_peak=eq; notes.append((udays[di],'Pause level: down 10% from the high, no new trades for 5 days'))
    if eq<=week_start*(1-r['bad_week_loss_pct']/100) and not bad_week: bad_week=True; notes.append((udays[di],'Bad week: down 5% this week, no new trades until Monday'))
tr=pd.DataFrame(trades); cv=pd.DataFrame(curve,columns=['date','account']).set_index('date')
tr.to_csv('data/cache/intraday_account_trades.csv',index=False); cv.to_csv('data/cache/intraday_account_curve.csv')
print(tr.round(2).to_string()); print(notes)
w=tr.pnl[tr.pnl>0].sum(); l=-tr.pnl[tr.pnl<=0].sum()
print(dict(trades=len(tr),start=start,end=round(cv.account.iloc[-1],2),ret=round((cv.account.iloc[-1]/start-1)*100,1),won=int((tr.pnl>0).sum()),avg=round(tr.ret.mean(),2),pf=round(w/l,2),
           fees_est=round(len(tr)*0.70,2),maxdd=round(-(cv.account/cv.account.cummax()-1).min()*100,1),by_reason=tr.groupby('why_out').agg(n=('ret','size'),avg=('ret','mean')).round(2).to_dict()))
cv.index=pd.to_datetime(cv.index); print(cv.account.resample('W-FRI').last().round(0).to_string())
print(tr.groupby('symbol').agg(n=('ret','size'),pnl=('pnl','sum')).sort_values('pnl').round(2).to_string())
