import os; WORK = os.environ.get("RISERS_WORK", "/tmp/risers/")   # scratch folder for intermediate files
"""Structured entries after a stock first closes 10% above its open. Every condition uses bars up to and including
bar t; the trade enters at the open of bar t+1. Costs: modelled spread + IBKR Tiered both ways on $600."""
import numpy as np, pandas as pd, json
D=WORK+""
SPREAD_COEF=(11.89092653,0.07239949,-0.32155773,-0.19047288,-0.14069773)
def fee(px,stake=600.0):
    sh=max(1.0,np.floor(stake/px)); val=sh*px
    return (min(max(0.35,0.0035*sh),0.01*val)+0.0032*sh)/val
ev=pd.read_parquet(D+"events.parquet"); ev=ev[(ev.X==0.10)&(ev.cdv>=2.5e5)].reset_index(drop=True)
z=np.load(D+"arr.npz"); O,H,L,C,V=(z[k] for k in "ohlcv")
sd=pd.read_parquet(D+"stock_days2.parquet").reset_index(drop=True)
lastk_day=pd.Series(np.where(np.isfinite(C).any(1),389-np.isfinite(C)[:,::-1].argmax(1),0)).groupby(sd.day.to_numpy()).transform("max").to_numpy()
rows=[]
def cost(px,adv,cdv,k):
    sp=np.exp(SPREAD_COEF[0]+SPREAD_COEF[1]*np.log(px)+SPREAD_COEF[2]*np.log(max(adv,1))+SPREAD_COEF[3]*np.log1p(cdv)+SPREAD_COEF[4]*np.log1p(k))
    return min(sp,300)/1e4+2*fee(px)
def enter(o,c,t,last):
    """open of the bar after t (next traded bar within 5 minutes)"""
    for j in range(t+1,min(t+6,last+1)):
        if np.isfinite(o[j]): return j,float(o[j])
    return None,None
for i,day,sym,k,adv in zip(ev.i.to_numpy(),ev.day.to_numpy(),ev.symbol.to_numpy(),ev.k.to_numpy(),ev.adv.to_numpy()):
    o,h,l,c,v=O[i],H[i],L[i],C[i],V[i]; last=int(lastk_day[i])
    fin=np.isfinite(c)
    cf=pd.Series(c).ffill().to_numpy()
    cdv=np.nancumsum(np.nan_to_num(v)*np.nan_to_num(c)); cumv=np.cumsum(np.nan_to_num(v))
    vw=cdv/np.maximum(cumv,1)
    hh=np.where(np.isfinite(h),h,-np.inf); ll=np.where(np.isfinite(l),l,np.inf)
    first=int(np.argmax(fin)); open0=float(o[first])
    if not np.isfinite(adv): adv=float(cdv[k])
    def out(name,t,holds):
        j,px=enter(o,c,t,last)
        if j is None or px<1 or j>last-5: return
        cst=cost(px,adv,float(cdv[t]),j)
        for hd in holds:
            x=last if hd is None else min(j+hd,last)
            rows.append((day,sym,f"{name}_h{hd or 'close'}",j,cf[x]/px-1,cst))
    # P1 flag break: pullback of p from the running high for 5+ minutes, then a close above that high (within 120 min)
    for p in (0.03,0.05):
        done=set()
        runhi=-np.inf; hi_t=k; pulled=False; pv=[]; 
        runhi=float(hh[:k+1].max()); hi_t=int(np.argmax(hh[:k+1]))
        for t in range(k+1,min(last-5,k+240)):
            if not fin[t]: continue
            if not pulled:
                if hh[t]>runhi: runhi=float(hh[t]); hi_t=t
                elif ll[t]<=runhi*(1-p): pulled=True
            if pulled and t-hi_t>=5 and c[t]>runhi:
                if t-hi_t<=120:
                    ru=np.nanmean(v[max(hi_t-4,0):hi_t+1]); pb=np.nanmean(v[hi_t+1:t]) if t>hi_t+1 else np.nan
                    out(f"P1_flag{int(p*100)}_any",t,(15,30,60,None))
                    if np.isfinite(pb) and pb<0.5*ru: out(f"P1_flag{int(p*100)}_quiet",t,(15,30,60,None))
                break
    # P2 VWAP touch and go: first touch of VWAP (low within 0.5%) 5+ min after the trigger, then within 15 min a close above the prior bar's high and above VWAP
    for t in range(k+5,last-5):
        if fin[t] and ll[t]<=vw[t]*1.005:
            for u in range(t+1,min(t+16,last-5)):
                if fin[u] and fin[u-1] and c[u]>h[u-1] and c[u]>vw[u]:
                    out("P2_vwap_go",u,(15,30,60,None)); break
            break
    # P3 midday base break: triggered before 11:30; later a 60-minute range of 4% or less while still 8%+ above the open, then a close above that range
    if k<120:
        for t in range(max(150,k+60),min(330,last-5)):
            if not fin[t]: continue
            hi60=hh[t-60:t].max(); lo60=ll[t-60:t].min()
            if np.isfinite(hi60) and np.isfinite(lo60) and hi60/lo60-1<=0.04 and lo60>=open0*1.08 and c[t]>hi60:
                out("P3_base_break",t,(30,60,None)); break
    # P4 strong close: at 15:55 within 2% of the day high and 10%+ above the open -> buy the close (overnight in panel step)
    if last==389 and fin[385:390].any():
        px=cf[385]
        if px>=0.98*hh[:386].max() and px>=open0*1.10 and px>=1:
            rows.append((day,sym,"P4_strong_close",389,np.nan,cost(float(cf[389]),adv,float(cdv[389]),389)))
df=pd.DataFrame(rows,columns=["day","symbol","version","k","ret","cost"])
df.to_parquet(D+"pattern_trades.parquet"); print(df.groupby("version").size())
