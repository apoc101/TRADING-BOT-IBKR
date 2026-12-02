"""Shared loading and features for the AXIOM NASDAQ-momentum retest (rules from AXIOM_2026-12-01.md, sections 3, 5, 6)."""
import os, numpy as np, pandas as pd
AX='/tmp/claude-0/-home-user/75e128de-944d-5afd-bf1d-de2eb66fee3c/scratchpad/axiom'
def _part(f):
    z=np.load(f); return pd.DataFrame(dict(d=z['date'],bar=z['bar'],o=z['o'],h=z['h'],l=z['l'],c=z['c'],v=z['v']))
def load_sym(sym):
    if os.path.exists(f'{AX}/bars5/{sym}.npz'): df=_part(f'{AX}/bars5/{sym}.npz')
    else:
        ps=[_part(f'{AX}/seg/{p}/{sym}.npz') for p in ('old','recent') if os.path.exists(f'{AX}/seg/{p}/{sym}.npz')]
        if not ps: return None
        df=pd.concat(ps)
    if len(df)==0: return None
    df=df.drop_duplicates(['d','bar']).sort_values(['d','bar'])
    n=df.groupby('d').bar.transform('size'); df=df[n==78]
    if len(df)==0: return None
    D=df.d.unique(); k=len(D)
    A={c:df[c].to_numpy(float).reshape(k,78) for c in 'ohlcv'}
    A['dates']=D; return A
def load_qqq():
    q=pd.read_pickle(f'{AX}/qqq_rth.pkl')
    k=q.date.nunique(); dates=np.array([int(d.strftime('%Y%m%d')) for d in sorted(q.date.unique())])
    A={c:q[n].to_numpy(float).reshape(k,78) for c,n in zip('ohlcv',['open','high','low','close','volume'])}
    tp=(A['h']+A['l']+A['c'])/3; vw=np.cumsum(tp*A['v'],1)/np.cumsum(A['v'],1)
    up=(A['c']>vw)&(A['c']>A['o'][:,:1]); dn=(A['c']<vw)&(A['c']<A['o'][:,:1])
    return dict(zip(dates,up)), dict(zip(dates,dn))
def features(A):
    o,h,l,c,v=A['o'],A['h'],A['l'],A['c'],A['v']; D=len(c)
    tp=(h+l+c)/3; cv=np.cumsum(v,1); vw=np.cumsum(tp*v,1)/np.maximum(cv,1)
    # relative volume: cumulative volume vs mean at same bar over the 20 prior full sessions
    cs=np.cumsum(np.vstack([np.zeros((1,78)),cv]),0)
    rv=np.full((D,78),np.nan)
    if D>20: rv[20:]=cv[20:]/((cs[20:D]-cs[0:D-20])/20)
    # ATR: simple mean of 14 true ranges inside the session (needs 15 bars -> bar 14 = 10:40-10:45 completed)
    pc=np.concatenate([c[:,:1],c[:,:-1]],1)
    tr=np.maximum(h-l,np.maximum(abs(h-pc),abs(l-pc))); tr[:,0]=np.nan
    atr=np.full((D,78),np.nan)
    for i in range(14,78): atr[:,i]=tr[:,i-13:i+1].mean(1)
    def roll(x,f,a,b):  # f over columns i-a..i-b inclusive, for each i
        out=np.full((D,78),np.nan)
        for i in range(a,78): out[:,i]=f(x[:,i-a:i-b+1],1)
        return out
    h3=roll(h,np.max,3,1); l3=roll(l,np.min,3,1); h3p=roll(h,np.max,6,4); l3p=roll(l,np.min,6,4)  # code: windows exclude the signal bar
    c3=np.full((D,78),np.nan); c3[:,3:]=c[:,3:]-c[:,:-3]
    mom_up=(c3>=0.5*atr)&(h3>h3p)&(l3>l3p); mom_dn=(-c3>=0.5*atr)&(h3<h3p)&(l3<l3p)
    h12=roll(h,np.max,12,1); l12=roll(l,np.min,12,1)
    orh=h[:,:6].max(1,keepdims=True); orl=l[:,:6].min(1,keepdims=True)
    pdh=np.full((D,1),np.nan); pdl=np.full((D,1),np.nan); pdh[1:,0]=h[:-1].max(1); pdl[1:,0]=l[:-1].min(1)
    cp=np.concatenate([c[:,:1],c[:,:-1]],1)
    st_up=((c>h12)&(cp<=h12))|((c>pdh)&(cp<=pdh))|((c>orh)&(cp<=orh))  # code: fresh cross only
    st_dn=((c<l12)&(cp>=l12))|((c<pdl)&(cp>=pdl))|((c<orl)&(cp>=orl))
    # daily eligibility known before the open: prior close $5-$500, 20-day average volume >= 1m shares
    dv=v.sum(1); adv=np.full(D,np.nan); prevc=np.full(D,np.nan)
    if D>20: adv[20:]=np.convolve(dv,np.ones(20)/20,'valid')[:-1]
    prevc[1:]=c[:-1,-1]
    elig=(prevc>=5)&(prevc<=500)&(adv>=1e6)
    return dict(vw=vw,rv=rv,atr=atr,mom_up=mom_up,mom_dn=mom_dn,st_up=st_up,st_dn=st_dn,h3=h3,l3=l3,adv=adv,prevc=prevc,elig=elig)
