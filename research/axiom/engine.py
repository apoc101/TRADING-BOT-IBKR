"""Independent re-implementation of AXIOM ruleset QQQ-RTH-MULTISTRATEGY-5M-2026-11-25-v2 (report section 3-5)."""
import math, datetime as dt
import numpy as np, pandas as pd

SLIP=0.02; SHARES=10
def rc(x): return math.floor(x*100+0.5)/100
def stop_below(lows, buf=0.02): return math.floor((min(lows)-buf)*100)/100
def stop_above(highs, buf=0.02): return math.ceil((max(highs)+buf)*100)/100

def indicators(o,h,l,c,v):
    n=len(c); tp=(h+l+c)/3
    cv=np.cumsum(v); vw=np.cumsum(tp*v)/cv
    sd=np.sqrt(np.maximum(0,np.cumsum(tp*tp*v)/cv-vw*vw))
    def ema(k):
        e=np.empty(n); e[0]=c[0]
        for i in range(1,n): e[i]=c[i]*k+e[i-1]*(1-k)
        return e
    e9,e21=ema(2/10),ema(2/22)
    rsi=np.full(n,50.0); ch=np.diff(c)
    for i in range(14,n):
        w=ch[i-14:i]; g=w[w>0].sum(); ls=-w[w<0].sum()
        if ls==0: rsi[i]=100.0 if g>0 else 50.0
        else: rsi[i]=100*g/(g+ls)
    bm=np.empty(n); bs=np.empty(n)
    for i in range(n):
        w=c[max(0,i-19):i+1]; bm[i]=w.mean(); bs[i]=w.std()
    return dict(vw=vw,sd=sd,e9=e9,e21=e21,rsi=rsi,bm=bm,bs=bs)

# Each detector: (i, ctx) -> None or (d, stop, ('R',mult) | ('VWAP',None))
def det_pdb(i,X):
    if X['pdh'] is None or not (6<=i<=65): return None
    c=X['c']
    if c[i-1]<=X['pdh'] and c[i]>X['pdh']: return (1, stop_below(X['l'][i-5:i+1]), ('R',1.5))
    if c[i-1]>=X['pdl'] and c[i]<X['pdl']: return (-1, stop_above(X['h'][i-5:i+1]), ('R',1.5))
def det_orf(i,X):
    if not (7<=i<=50) or X['orh']-X['orl']<0.08: return None
    c=X['c']; H,L=X['orh'],X['orl']
    if not (L<c[i]<H): return None
    if c[i-1]>H: return (-1, stop_above(X['h'][i-1:i+1]), ('R',1.5))
    if c[i-1]<L: return (1, stop_below(X['l'][i-1:i+1]), ('R',1.5))
def det_orb(i,X):
    if not (6<=i<=50) or X['orh']-X['orl']<0.08: return None
    c=X['c']; H,L=X['orh'],X['orl']
    if c[i-1]<=H and c[i]>H: return (1, L, ('R',1.5))
    if c[i-1]>=L and c[i]<L: return (-1, H, ('R',1.5))
def det_vwr(i,X):
    if not (12<=i<=70): return None
    vw,sd,o,c,h,l=X['vw'],X['sd'],X['o'],X['c'],X['h'],X['l']
    if sd[i]<0.03: return None
    p=i-1
    if h[p]>vw[p]+2*sd[p] and o[i]<=vw[i]+sd[i] and c[i]<=vw[i]+sd[i] and o[i]>vw[i] and c[i]>vw[i]:
        return (-1, stop_above(h[p:i+1]), ('VWAP',None))
    if l[p]<vw[p]-2*sd[p] and o[i]>=vw[i]-sd[i] and c[i]>=vw[i]-sd[i] and o[i]<vw[i] and c[i]<vw[i]:
        return (1, stop_below(l[p:i+1]), ('VWAP',None))
def det_rsi(i,X):
    if not (15<=i<=65): return None
    r,c=X['rsi'],X['c']
    if r[i-1]<=30 and r[i]>30 and c[i]>c[i-1]: return (1, stop_below(X['l'][i-1:i+1]), ('R',1.5))
    if r[i-1]>=70 and r[i]<70 and c[i]<c[i-1]: return (-1, stop_above(X['h'][i-1:i+1]), ('R',1.5))
def det_vwc(i,X):
    if not (24<=i<=65): return None
    vw,e9,e21,o,h,l,c=X['vw'],X['e9'],X['e21'],X['o'],X['h'],X['l'],X['c']; p=i-1
    if vw[i]>vw[i-6] and e9[i]>e21[i] and c[p]>vw[p] and l[i]<=vw[p] and c[i]>vw[i] and c[i]>o[i]:
        return (1, stop_below(l[p:i+1]), ('R',1.8))
    if vw[i]<vw[i-6] and e9[i]<e21[i] and c[p]<vw[p] and h[i]>=vw[p] and c[i]<vw[i] and c[i]<o[i]:
        return (-1, stop_above(h[p:i+1]), ('R',1.8))
def det_swp(i,X):
    if not (12<=i<=65): return None
    o,h,l,c=X['o'],X['h'],X['l'],X['c']
    H12=h[i-12:i].max(); L12=l[i-12:i].min()
    if not (L12<c[i]<H12) or (l[i]<L12 and h[i]>H12): return None
    if l[i]<L12 and c[i]>o[i]: return (1, stop_below(l[i:i+1]), ('R',1.5))
    if h[i]>H12 and c[i]<o[i]: return (-1, stop_above(h[i:i+1]), ('R',1.5))
def det_bol(i,X):
    if not (20<=i<=65): return None
    bm,bs,c=X['bm'],X['bs'],X['c']; p=i-1
    if bs[p]<0.03 or bs[i]<0.03: return None
    lo_p,hi_p=bm[p]-2*bs[p],bm[p]+2*bs[p]; lo,hi=bm[i]-2*bs[i],bm[i]+2*bs[i]
    if c[p]<lo_p and c[i]>=lo and c[i]<bm[i] and c[i]>c[p]: return (1, stop_below(X['l'][p:i+1]), ('R',1.5))
    if c[p]>hi_p and c[i]<=hi and c[i]>bm[i] and c[i]<c[p]: return (-1, stop_above(X['h'][p:i+1]), ('R',1.5))
def det_ema(i,X):
    if not (24<=i<=65): return None
    e9,e21,c=X['e9'],X['e21'],X['c']; p=i-1
    if e9[i]>e21[i] and e21[i]>e21[i-4] and c[p]<=e9[p] and c[i]>e9[i]:
        return (1, stop_below(X['l'][p:i+1],0.01), ('R',1.8))
    if e9[i]<e21[i] and e21[i]<e21[i-4] and c[p]>=e9[p] and c[i]<e9[i]:
        return (-1, stop_above(X['h'][p:i+1],0.01), ('R',1.8))
def det_cmp(i,X):
    if not (24<=i<=65): return None
    h,l,c=X['h'],X['l'],X['c']
    bh,bl=h[i-6:i].max(),l[i-6:i].min(); ch_,cl=h[i-24:i-6].max(),l[i-24:i-6].min()
    w=bh-bl
    if w<0.08 or w>0.6*(ch_-cl): return None
    if c[i]>bh and c[i-1]<=bh: return (1, stop_below(l[i-6:i]), ('R',1.8))
    if c[i]<bl and c[i-1]>=bl: return (-1, stop_above(h[i-6:i]), ('R',1.8))

STRATS={'Previous Day High/Low Breakout':det_pdb,'Opening Range Fakeout':det_orf,'Opening Range Breakout':det_orb,
 'VWAP Reversion':det_vwr,'RSI Mean Reversion':det_rsi,'VWAP Trend Continuation':det_vwc,'Swing Sweep Reversal':det_swp,
 'Bollinger Band Reversion':det_bol,'EMA Trend Pullback':det_ema,'Volatility Compression Breakout':det_cmp}

def simulate(i,sig,X,delay=0):
    d,stop,(tk,mult)=sig
    j=i+1+delay
    if j>77: return None
    o,h,l,c=X['o'],X['h'],X['l'],X['c']
    entry=rc(o[j]+d*SLIP); risk=d*(entry-stop)
    if risk<=0.03 or risk>entry*0.015: return None
    target=rc(entry+d*risk*mult) if tk=='R' else rc(X['vw'][i])
    if d*(target-entry)<=0.4*risk: return None
    last=min(j+11,77); raw=None; why='time'
    for k in range(j,last+1):
        if (d==1 and l[k]<=stop) or (d==-1 and h[k]>=stop):
            raw=o[k] if d*(o[k]-stop)<0 else stop; why='stop'; break
        if (d==1 and h[k]>=target) or (d==-1 and l[k]<=target):
            raw=target; why='target'; break
    else: k=last; raw=c[last]
    ex=rc(raw-d*SLIP)
    pnl=rc(d*(ex-entry)*SHARES)
    # frictionless version (no slippage) for "before costs" figures
    raw_entry=o[j]
    return dict(sig_bar=i,entry_bar=j,exit_bar=k,dir=d,entry=entry,stop=stop,target=target,exit=ex,why=why,
                risk=risk,pnl=pnl,net_r=pnl/(risk*SHARES),raw_entry=raw_entry,raw_exit=raw,
                gross_pct=d*(raw-raw_entry)/raw_entry*100, slip_pct=d*(ex-entry)/entry*100)

def run(df, strats=STRATS, delay=0):
    days=sorted(df.date.unique()); g={d:x for d,x in df.groupby('date')}
    rows=[]; prev=None
    for si,day in enumerate(days):
        x=g[day]; o,h,l,c,v=(x[k].to_numpy(float) for k in ['open','high','low','close','volume'])
        X=dict(o=o,h=h,l=l,c=c,**indicators(o,h,l,c,v)); X['orh']=h[:6].max(); X['orl']=l[:6].min()
        X['pdh']=X['pdl']=None
        if prev is not None:
            gap=(day-prev[0]).days
            if (gap==1 or (day.weekday()==0 and gap==3)) and abs(o[0]/prev[3]-1)<0.35: X['pdh'],X['pdl']=prev[1],prev[2]  # 0.35 guard skips share-split days (raw prices)
        for name,det in strats.items():
            for i in range(6,77):
                s=det(i,X)
                if s is None: continue
                t=simulate(i,s,X,delay)
                if t: rows.append(dict(strategy=name,date=day,session_idx=si,**t)); break
        prev=(day,h.max(),l.min(),c[-1])
    return pd.DataFrame(rows), len(days)

def summarise(t, nsess):
    out=[]
    cut=math.floor(0.7*nsess)
    for name in STRATS:
        s=t[t.strategy==name]
        if s.empty: out.append(dict(strategy=name,trades=0)); continue
        p=s.pnl; cum=p.cumsum(); dd=(np.maximum.accumulate(np.r_[0,cum.values])[1:]-cum.values).max()
        pos,neg=p[p>0].sum(),-p[p<0].sum()
        out.append(dict(strategy=name,trades=len(s),win=(p>0).mean()*100,pnl=p.sum(),pf=pos/neg if neg else np.inf,
            avg=p.mean(),maxdd=max(dd,0),first70=s[s.session_idx<cut].pnl.sum(),last30=s[s.session_idx>=cut].pnl.sum(),
            long=s[s.dir==1].pnl.sum(),short=s[s.dir==-1].pnl.sum(),
            gross_pct=s.gross_pct.mean(),slip_pct=s.slip_pct.mean()))
    return pd.DataFrame(out)
