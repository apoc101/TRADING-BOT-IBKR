"""Effect of the time of day on the market-wide 2.5%-below-VWAP trade: skip the first half hour, the last hour, or both."""
import numpy as np, pandas as pd, warnings, runpy, io, contextlib
warnings.filterwarnings('ignore'); pd.set_option('display.width',250)
with contextlib.redirect_stdout(io.StringIO()):
    M=runpy.run_path('research/intraday_vwap/10_market_wide_scored.py')
G,On,Hn,Ln,dnum,udays,warm,score_prev,cols,COST=[M[k] for k in 'G On Hn Ln dnum udays warm score_prev cols COST'.split()]
def signals(first_bar,last_bar):
    """signal bars first_bar..last_bar inclusive (bar 0 = 09:30-09:45); the buy is at the next bar's open"""
    ev=[]
    for di in range(len(udays)):
        idx=np.where(dnum==di)[0]
        if not warm[idx].any(): continue
        sc=score_prev.loc[pd.Timestamp(udays[di])].reindex(cols).to_numpy(float)
        cond=(G[idx]<=-2.5); cond[:first_bar]=False; cond[last_bar+1:]=False
        first=np.where(cond.any(axis=0),cond.argmax(axis=0),-1)
        for j in np.where(first>=0)[0]:
            b=first[j]+1; pr=On[idx[b],j]
            if np.isfinite(pr) and np.isfinite(sc[j]): ev.append((sc[j],b,On[idx[b:],j]/pr-1,Hn[idx[b:],j]/pr-1,Ln[idx[b:],j]/pr-1,di))
    return ev
def res(ev,tp,sl):
    out=[]
    for sc,b,o,h,l,di in ev:
        for k in range(len(o)):
            if k==len(o)-1: r=o[k]; break
            if sl is not None and l[k]<=-sl/100: r=min(-sl/100,o[k]) if k>0 else -sl/100; break
            if tp is not None and h[k]>=tp/100: r=max(tp/100,o[k]) if k>0 else tp/100; break
        out.append(r-COST)
    return np.array(out)
# buy time = (bar+1). buys at 09:45 -> signal bar 0; 10:00 -> bar 1; 15:00 -> bar 21; 15:30 -> bar 23 (last buy, sold at 15:45)
W={'Any time (buys 9:45 to 15:30)':(0,23),'Skip first half hour (10:00 to 15:30)':(1,23),'Skip last hour (9:45 to 14:45)':(0,20),
   'Skip both (10:00 to 14:45)':(1,20),'Used so far (10:30 to 15:00)':(3,21)}
rows=[]
for name,(a,b) in W.items():
    ev=signals(a,b); sc=np.array([e[0] for e in ev])
    for band,m in [('70+',sc>=70),('all scores',np.ones(len(ev),bool))]:
        r1=res(ev,1.5,4)[m]; r2=res(ev,2.5,2.5)[m]; r3=res(ev,5,2.5)[m]
        rows.append(dict(window=name,score=band,trades=int(m.sum()),days=len({e[5] for e,mm in zip(ev,m) if mm}),tp15_sl4=r1.mean()*100,win=(r1>0).mean()*100,tp25_sl25=r2.mean()*100,tp5_sl25=r3.mean()*100))
print(pd.DataFrame(rows).round(2).to_string(index=False))
# by the time of the buy, any-time window
ev=signals(0,23); sc=np.array([e[0] for e in ev]); bb=np.array([e[1] for e in ev]); r1=res(ev,1.5,4); r0=res(ev,None,None)
bins=[(1,1,'9:45'),(2,3,'10:00-10:15'),(4,9,'10:30-11:45'),(10,17,'12:00-13:45'),(18,21,'14:00-15:00'),(22,24,'15:15-15:30')]
print('\nby buy time (New York):')
for lo,hi,lab in bins:
    m=(bb>=lo)&(bb<=hi); m7=m&(sc>=70)
    print(f"{lab:14s} all n={m.sum():4d} +1.5/-4: {r1[m].mean()*100:6.2f}%  hold to close: {r0[m].mean()*100:6.2f}% | 70+ n={m7.sum():3d} +1.5/-4: {(r1[m7].mean()*100 if m7.sum() else float('nan')):6.2f}%")
