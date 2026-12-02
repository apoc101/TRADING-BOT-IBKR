import pickle,numpy as np,pandas as pd,json
from sim import *
V={'S1':dict(entry='spike',N=0,stop_mode='pct',stop_pct=0.3,hold=5,tgt=None),'S2':dict(entry='stall',N=3,stop_mode='peak',cap=0.5,hold=10,tgt=None)}
def first_event(s,start,end):
    d,a=D[s]; c=a[:,3]
    for t in range(10,len(c)):
        if str(d[t])<start: continue
        if str(d[t])>end: break
        b=c[t-10:t].min()
        if c[t]/b-1>=1: return t,b,c[t]/b-1
    return None
EX=[('CAR','2026-03-01','2026-06-01','Avis Budget (CAR), your example'),
    ('DVLT','2025-09-01','2025-12-31','Datavault AI (DVLT), your example'),
    ('GME','2021-01-01','2021-03-31','GameStop, January 2021'),
    ('HKD','2022-07-15','2022-09-30','AMTD Digital (HKD), 2022 IPO squeeze'),
    ('AHMA','2026-01-15','2026-03-15','A 2026 example that worked'),
    ('QH','2026-05-01','2026-07-15','A 2026 example that went wrong'),('GNS','2023-01-01','2023-03-01','Genius Group, 2023: gap through the stop')]
out=[]
for s,a0,a1,title in EX:
    if s not in D: print('missing',s); continue
    fe=first_event(s,a0,a1)
    if not fe: print('no event',s); continue
    t,b,r=fe; d,a=D[s]
    raw=RAW.get(s); scale=(raw[t]/a[t,3]) if raw is not None and raw[t]>0 else 1
    lo=max(0,t-15); hi=min(len(d),t+45)
    bars=[[str(d[i]),*(a[i,:4]*scale).round(4).tolist()] for i in range(lo,hi)]
    trades={}
    for k,kw in V.items():
        x=trade(s,t,b,r,**kw)
        if x: trades[k]=dict(entry=x['entry'],ep=round(x['ep']*scale,4),exit=x['exit'],xp=round(x['exitpx']*scale,4),reason=x['reason'],net=round(x['net']*100,1),days=x['days'],stop=round(x['ep']*(1+x['stopfrac'])*scale,4))
        else: trades[k]=None
    print(s,str(d[t]),round(r,2),round(raw[t] if raw is not None else 0,2),trades)
    out.append(dict(sym=s,title=title,event=str(d[t]),run=round(r*100),evpx=round(float(a[t,3]*scale),3),bars=bars,trades=trades))
json.dump(out,open('examples.json','w'))
