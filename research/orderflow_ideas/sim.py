import numpy as np, pandas as pd
def fee(px,stake=600):
    sh=np.maximum(1,np.floor(stake/px)); val=sh*px
    comm=np.minimum(np.maximum(0.35,0.0035*sh),0.01*val)
    return (comm+0.0032*sh)/val   # per side, taker
def trades(g,sig,H,stake=600,last_entry=945,exit_by=958):
    """Long only. sig bool Series aligned to g (sorted symbol,date,bar). Entry next bar ask, exit H bars later at bid (or exit_by)."""
    mid=g.mid.values; s=g.spread_bps.values/1e4; tod=g.tod.values
    key=(g.symbol+'|'+g.date).to_numpy()
    n=len(g); out=[]; busy=-1
    for t in np.flatnonzero(sig.values):
        if t<=busy or tod[t]>=last_entry or tod[t]<570: continue
        e=t+1
        if e>=n or key[e]!=key[t]: continue
        x=e+H
        # clamp to same name-day and before exit_by
        while x>=n or key[x]!=key[t] or tod[x]>exit_by: x-=1
        if x<=e: continue
        if not (np.isfinite(mid[e]) and np.isfinite(mid[x]) and np.isfinite(s[e]) and np.isfinite(s[x])): continue
        ent=mid[e]*(1+s[e]/2); ex=mid[x]*(1-s[x]/2)
        gross=np.log(mid[x]/mid[e]); net=ex/ent-1-2*fee(ent,stake)
        out.append((g.date.iat[t],g.symbol.iat[t],tod[t],gross,net,s[e]*1e4))
        busy=x
    return pd.DataFrame(out,columns=['date','symbol','tod','gross','net','spr'])
DESIGN=['2026-12-09','2026-12-10','2026-12-11','2026-12-14']
def summ(tr,label):
    def st(x):
        if len(x)<2: return dict(n=len(x),net=np.nan,gross=np.nan,t=np.nan,days_pos=np.nan)
        dm=x.groupby('date').net.mean()
        tt=dm.mean()/(dm.std(ddof=1)/np.sqrt(len(dm))) if len(dm)>1 and dm.std()>0 else np.nan
        return dict(n=len(x),gross=x.gross.mean()*100,net=x.net.mean()*100,t=tt,days_pos=f"{(dm>0).sum()}/{len(dm)}")
    d=tr[tr.date.isin(DESIGN)]; c=tr[~tr.date.isin(DESIGN)]
    a=st(tr); r={'idea':label}
    r.update({f'all_{k}':v for k,v in a.items()})
    r.update({'des_net':st(d)['net'],'des_n':len(d),'chk_net':st(c)['net'],'chk_n':len(c)})
    return r
