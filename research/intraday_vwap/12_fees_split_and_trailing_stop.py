"""(a) Profit or loss before and after fees for the 60-day runs. (b) Trailing stop once the target is reached,
instead of selling at the target, on the market-wide 2.5%-below-VWAP trade."""
import numpy as np, pandas as pd, warnings, runpy, io, contextlib
warnings.filterwarnings('ignore'); pd.set_option('display.width',250)
with contextlib.redirect_stdout(io.StringIO()):
    M=runpy.run_path('research/intraday_vwap/11_entry_time_windows.py')
signals,COST=M['signals'],M['COST']
SLIP=0.0005
def comm(value,shares): return np.minimum(np.maximum(0.35,0.0035*shares),0.01*value)
print('==== (a) before and after fees, account logs (USD)')
for name,f,exit_slip in [('Intraday VWAP account, 46 trades','data/cache/intraday_account_trades.csv',None),('Scored swing account, 30 trades','data/cache/swing60_trades.csv','reason')]:
    t=pd.read_csv(f); sh=t['size']/t.entry
    c=comm(t['size'],sh)+comm(sh*t.exit,sh)+0.00003*sh*t.exit
    s_exit=SLIP*sh*t.exit*(1 if exit_slip is None else (t[exit_slip]!='target'))
    s=SLIP*t['size']+s_exit; gross=t.pnl+c+s
    print(f"{name}: n={len(t)} before fees {gross.sum():7.2f}  commissions {c.sum():6.2f}  buy/sell gap {s.sum():6.2f}  after fees {t.pnl.sum():7.2f} | winners before {int((gross>0).sum())} after {int((t.pnl>0).sum())} | avg trade before {(gross/t['size']).mean()*100:.2f}% after {(t.pnl/t['size']).mean()*100:.2f}% | avg size {t['size'].mean():.0f}")

def res(ev,tp,sl,trail=None,act=None):
    """gross result per trade. trail: once the high reaches tp, do not sell; keep a stop `trail` points under the highest
    price since (never below the original stop). 15-minute bars: the stop is checked against a bar's low before that
    bar's high can raise it; act = bar where the target was first reached (the trail starts from the next bar)."""
    out=[]; hit=[]
    for sc,b,o,h,l,di in ev:
        stop=-sl/100 if sl is not None else -9; trailing=False; peak=0
        for k in range(len(o)):
            if k==len(o)-1: r=o[k]; break
            if stop>-9 and l[k]<=stop: r=min(stop,o[k]) if k>0 else stop; break
            if tp is not None and h[k]>=tp/100:
                if trail is None: r=max(tp/100,o[k]) if k>0 else tp/100; break
                trailing=True
            if trailing: peak=max(peak,h[k]); stop=max(stop,peak-trail/100)
        out.append(r); hit.append(trailing)
    return np.array(out),np.array(hit)
ev=signals(3,21); sc=np.array([e[0] for e in ev]); d=np.array([e[5] for e in ev])
print('\n==== (a) candidate, per trade % (fees 0.32% per round trip at a 250 pound trade; 0.15% at 1,000)')
for band,m in [('70+',sc>=70),('50-69',(sc>=50)&(sc<70)),('<50',sc<50),('all',sc>-1)]:
    for tp,sl in [(1.5,4),(2.5,2.5),(5,2.5)]:
        g=res(ev,tp,sl)[0][m]; print(f"{band:6s} +{tp}/-{sl}: n={m.sum():4d} before {g.mean()*100:6.2f}%  after(250) {(g.mean()-COST)*100:6.2f}%  after(1000) {(g.mean()-0.0015)*100:6.2f}%  winners before {(g>0).mean()*100:3.0f}% after {(g>COST).mean()*100:3.0f}%")
print('\n==== (b) trailing stop once target reached; net of 0.32%')
rows=[]
for band,m in [('70+',sc>=70),('all scores',sc>-1)]:
    for tp,sl in [(1.5,4),(2.5,2.5),(5,2.5)]:
        g0=res(ev,tp,sl)[0][m]; row=dict(score=band,target=tp,stop=sl,trades=int(m.sum()),sell_at_target=(g0.mean()-COST)*100)
        for tr in [0.5,1.0,1.5,2.5]:
            g,hit=res(ev,tp,sl,tr); g,hit=g[m],hit[m]
            row[f'trail_{tr}']=(g.mean()-COST)*100
            if tr==1.5: row['reached_target']=int(hit.sum()); row['trail_better']=int((g>g0+1e-9).sum()); row['trail_worse']=int((g<g0-1e-9).sum()); row['best_trail_trade']=g.max()*100
        rows.append(row)
print(pd.DataFrame(rows).round(2).to_string(index=False))
# what happens after the target is reached: further high and close, all scores
for tp in [1.5,2.5,5]:
    ex=[]
    for s_,b,o,h,l,di in ev:
        k=np.argmax(h[:-1]>=tp/100) if (h[:-1]>=tp/100).any() else -1
        if k>=0: ex.append((h[k:-1].max()*100,o[-1]*100))
    ex=np.array(ex); print(f"after reaching +{tp}%: n={len(ex)}; later peak median +{np.median(ex[:,0]):.1f}%, went 2 points beyond target {(ex[:,0]>=tp+2).mean()*100:.0f}%, price at close median {np.median(ex[:,1]):+.1f}%, closed below target {(ex[:,1]<tp).mean()*100:.0f}%")
