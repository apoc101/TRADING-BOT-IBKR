"""Pass 1: scanner signals per stock. Score out of 5 (news removed): momentum + structure (both mandatory) + VWAP side
+ relative volume >= 1.5x + QQQ above/below its VWAP and session open. Signal bars 14..75 (first full assessment
10:45 ET; entry at next bar open, never in the final 5 minutes). Keeps the first 3 qualifying bars per day per threshold."""
import glob, os, numpy as np, pandas as pd, sys
from concurrent.futures import ProcessPoolExecutor
from common import *
OUT='p1'; os.makedirs(OUT,exist_ok=True)
QUP,QDN=load_qqq()
def syms():
    s={os.path.basename(f)[:-4] for f in glob.glob(f'{AX}/bars5/*.npz')+glob.glob(f'{AX}/seg/recent/*.npz')+glob.glob(f'{AX}/seg/old/*.npz')}
    return sorted(x for x in s if x not in ('TJX','QQQ'))
def one(sym):
    f=f'{OUT}/{sym}.pkl'
    if os.path.exists(f): return sym
    A=load_sym(sym)
    if A is None or len(A['dates'])<40: pd.to_pickle((None,None),f); return sym
    F=features(A); D=len(A['dates']); c=A['c']
    qu=np.array([QUP.get(d,np.zeros(78,bool)) for d in A['dates']]); qd=np.array([QDN.get(d,np.zeros(78,bool)) for d in A['dates']])
    has_q=np.array([d in QUP for d in A['dates']])
    rv=np.nan_to_num(F['rv'])>=1.5
    L=F['mom_up']&F['st_up']; S=F['mom_dn']&F['st_dn']
    sL=2+(c>F['vw'])+rv+qu; sS=2+(c<F['vw'])+rv+qd
    ok=F['elig'][:,None]&has_q[:,None]&~np.isnan(F['rv'])
    side=np.where(L&~S,1,np.where(S&~L,-1,0))*ok
    score=np.where(side==1,sL,np.where(side==-1,sS,0))
    score[:,:14]=0; score[:,76:]=0
    rows=[]
    for k in (3,4,5):
        m=score>=k
        cum=np.cumsum(m,1)
        dd,ii=np.nonzero(m&(cum<=3))
        for d,i in zip(dd,ii): rows.append((A['dates'][d],i,side[d,i],score[d,i],F['rv'][d,i],k))
    sig=pd.DataFrame(rows,columns=['date','bar','side','score','rv','k'])
    day=pd.DataFrame(dict(date=A['dates'],prevc=F['prevc'],adv=F['adv'],elig=F['elig']&has_q&~np.isnan(F['rv'][:,0])))
    pd.to_pickle((sig,day),f); return sym
if __name__=='__main__':
    S=syms(); print(len(S),flush=True)
    with ProcessPoolExecutor(4) as ex:
        for n,_ in enumerate(ex.map(one,S,chunksize=4)):
            if n%100==0: print(n,flush=True)
    print('done')
