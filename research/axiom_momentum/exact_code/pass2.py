"""Pass 2: simulate exits for every scanner entry and every matched control entry.
Entry at next bar open (mid). Stop: low/high of last 3 completed bars -/+ 0.1 ATR (cent-rounded away); rejected if
> 1.5% of entry or < $0.02. Target 2R. Stop checked before target in the same bar; a gap through the stop fills at the open.
Modes: 0 fixed (stop/target, exit at 30 min), 1 adaptive (from +1R trail behind 3-bar structure and >= 1 ATR from the close,
target extends to close +/- 2 ATR; after 30 min holds only if that bar is a fresh same-side signal that tightened the stop; 2 h cap),
2 partial (half at 2R, runner stop to entry, runner target 4R, then managed as adaptive). Everything closes by 16:00."""
import os, glob, math, numpy as np, pandas as pd
from numba import njit
from concurrent.futures import ProcessPoolExecutor
from common import *
OUT='p2'; os.makedirs(OUT,exist_ok=True)

@njit(cache=True)
def sim(o,h,l,c,atr,mu,md,su,sd,i,s,mode,entry,stop,R):
    tgt=entry+s*2*R; frac=1.0; acc=0.0; legs=0; half_done=False
    for j in range(i+1,78):
        # stop
        if (s==1 and o[j]<=stop) or (s==-1 and o[j]>=stop):
            acc+=frac*o[j]; legs+=1; return acc,legs,j,1
        if (s==1 and l[j]<=stop) or (s==-1 and h[j]>=stop):
            acc+=frac*stop; legs+=1; return acc,legs,j,1
        if (s==1 and h[j]>=tgt) or (s==-1 and l[j]<=tgt):
            if mode==2 and not half_done:
                acc+=0.5*tgt; legs+=1; frac=0.5; half_done=True
                stop=entry; tgt=entry+s*4*R
            else:
                acc+=frac*tgt; legs+=1; return acc,legs,j,2
        held=j-i; tightened=False
        if mode>=1 and j>=3 and not math.isnan(atr[j]):
            if s*(c[j]-entry)>=R:
                if s==1:
                    ns=min(min(l[j],l[j-1]),min(l[j-2],l[j-3]))-0.1*atr[j]; ns=min(ns,c[j]-atr[j])
                    if ns>stop:
                        stop=ns; tightened=True; tgt=max(tgt,c[j]+2*atr[j])
                else:
                    ns=max(max(h[j],h[j-1]),max(h[j-2],h[j-3]))+0.1*atr[j]; ns=max(ns,c[j]+atr[j])
                    if ns<stop:
                        stop=ns; tightened=True; tgt=min(tgt,c[j]-2*atr[j])
        if j==77 or held>=24:
            acc+=frac*c[j]; legs+=1; return acc,legs,j,3
        if held>=6:
            if mode==0:
                acc+=frac*c[j]; legs+=1; return acc,legs,j,3
            fresh=(s==1 and mu[j] and su[j]) or (s==-1 and md[j] and sd[j])
            if not (fresh and tightened):
                acc+=frac*c[j]; legs+=1; return acc,legs,j,3
    return acc,legs,77,3

def one(sym):
    f=f'{OUT}/{sym}.pkl'
    if os.path.exists(f): return sym
    ent=ENT.get(sym)
    if ent is None or len(ent)==0: pd.to_pickle(None,f); return sym
    A=load_sym(sym); F=features(A)
    di={d:n for n,d in enumerate(A['dates'])}
    rows=[]
    for date,i,s in ent:
        d=di.get(date)
        if d is None: rows.append((date,i,s,0,np.nan,np.nan,*[np.nan]*12)); continue
        o,h,l,c=A['o'][d],A['h'][d],A['l'][d],A['c'][d]; at=F['atr'][d]
        entry=o[i+1]
        if s==1: stop=math.floor((min(l[i-3:i+1])-0.1*at[i])*100+1e-9)/100   # code: last 4 bars
        else: stop=math.ceil((max(h[i-3:i+1])+0.1*at[i])*100-1e-9)/100
        chase=s*(entry-c[i])/at[i]
        if chase>0.35 or chase<-0.5: rows.append((date,i,s,0,entry,np.nan,*[np.nan]*12)); continue   # code: entry within +0.35/-0.5 ATR of signal close
        R=s*(entry-stop)
        if not (R>=0.02 and R<=0.015*entry): rows.append((date,i,s,0,entry,R,*[np.nan]*12)); continue
        out=[]
        for mode in range(3):
            acc,legs,j,why=sim(o,h,l,c,at,F['mom_up'][d],F['mom_dn'][d],F['st_up'][d],F['st_dn'][d],i,s,mode,entry,stop,R)
            out+= [s*(acc-entry)/entry*100, legs, j, why]
        rows.append((date,i,s,1,entry,R,*out))
    cols=['date','bar','side','valid','entry','R']+[f'{x}{m}' for m in range(3) for x in ('gross','legs','xbar','why')]
    df=pd.DataFrame(rows,columns=cols); df['sym']=sym
    df['vol']=[A['v'][di[d],i] if d in di else np.nan for d,i in zip(df.date,df.bar)]
    pd.to_pickle(df,f); return sym

def build():
    sig=pd.read_pickle('signals.pkl'); fc=pd.read_pickle('first_with_controls.pkl')
    a=sig[['sym','date','bar','side']]
    b=fc.dropna(subset=['ctrl'])[['ctrl','date','bar','side']].rename(columns={'ctrl':'sym'})
    e=pd.concat([a,b]).drop_duplicates()
    return {s:list(zip(x.date,x.bar,x.side)) for s,x in e.groupby('sym')}
ENT=build()
if __name__=='__main__':
    S=sorted(ENT); print(len(S),sum(len(v) for v in ENT.values()),flush=True)
    with ProcessPoolExecutor(4) as ex:
        for n,_ in enumerate(ex.map(one,S,chunksize=2)):
            if n%100==0: print(n,flush=True)
    print('done')
