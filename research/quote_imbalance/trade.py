import numpy as np, pandas as pd
TICK=0.01
def fee(px,stake,maker):
    sh=max(1.0,np.floor(stake/px))
    val=sh*px
    comm=min(max(0.35,0.0035*sh),0.01*val)
    exch=(0.0005 if maker else 0.0032)*sh
    return (comm+exch)/val
def run(g,sig,dirn,mode='taker',H=5,W=5,stake=600,exitmode='taker',fillrule='through',long_only=False):
    """g grid frame sorted by symbol,date,bar; sig bool array; dirn +1/-1 array."""
    mid=g.mid.values; s=g.spread_bps.values/1e4
    bid=mid*(1-s/2); ask=mid*(1+s/2)
    key=(g.symbol.astype(object)+g.date.astype(object)).to_numpy()
    n=len(g); trades=[]; i=0
    sig_idx=np.flatnonzero(sig)
    busy_until=-1
    for t in sig_idx:
        if t<=busy_until: continue
        d=dirn[t]
        if long_only and d<0: continue
        # need same name-day horizon
        last=t+W+H+1
        if last>=n or key[last]!=key[t]: continue
        e_maker=mode!='taker'
        if mode=='taker':
            f=t; entry=ask[t] if d>0 else bid[t]
        else:
            L=bid[t] if d>0 else ask[t]
            f=None
            for j in range(t+1,t+W+1):
                if fillrule=='midthru':
                    hit = mid[j]<=L if d>0 else mid[j]>=L
                elif d>0:
                    hit = bid[j]<=L-TICK+1e-9 if fillrule=='through' else bid[j]<=L+1e-9
                else:
                    hit = ask[j]>=L+TICK-1e-9 if fillrule=='through' else ask[j]>=L-1e-9
                if hit: f=j; break
            if f is None:
                trades.append((t,d,np.nan,np.nan,0)); busy_until=t+W; continue
            entry=L
        x_maker=False; xp=None
        if exitmode=='passive':
            A=ask[f] if d>0 else bid[f]
            for k in range(f+1,f+H+1):
                if fillrule=='midthru':
                    ok=(d>0 and mid[k]>=A) or (d<0 and mid[k]<=A)
                else:
                    ok=(d>0 and ask[k]>=A+TICK-1e-9) or (d<0 and bid[k]<=A-TICK+1e-9)
                if ok:
                    xp=A; x_maker=True; xk=k; break
        if xp is None:
            xk=f+H; xp=bid[xk] if d>0 else ask[xk]
        gross=d*(xp-entry)/entry
        net=gross-fee(entry,stake,e_maker)-fee(xp,stake,x_maker)
        trades.append((t,d,gross,net,1)); busy_until=xk
    T=pd.DataFrame(trades,columns=['t','d','gross','net','filled'])
    ti=T.t.to_numpy(dtype=int); T['symbol']=g.symbol.to_numpy(dtype=object)[ti]; T['date']=g.date.to_numpy(dtype=object)[ti]
    T['midret']=np.nan
    return T
def summ(T):
    F=T[T.filled==1]
    if len(F)==0: return dict(sig=len(T),n=0)
    byday=F.groupby('date').net.mean()
    return dict(sig=len(T),n=len(F),fill=round(len(F)/len(T),2),gross_bps=round(F.gross.mean()*1e4,1),net_bps=round(F.net.mean()*1e4,1),
                win=round((F.net>0).mean(),2),days_pos=int((byday>0).sum()),days=len(byday),
                t=round(F.net.mean()/(F.net.std(ddof=1)/np.sqrt(len(F))),2) if len(F)>2 else np.nan)
