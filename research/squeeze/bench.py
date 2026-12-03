import pickle,numpy as np,pandas as pd,random
from sim import *
# date -> list of (sym, idx) eligible: dollar vol >= 5m on prior day, price>0
def build_index():
    idx={}
    for s,(d,a) in D.items():
        c=a[:,3]; v=a[:,4]; dv=c*v
        ok=np.where(dv[:-1]>=5e6)[0]+1
        for i in ok: idx.setdefault(d[i],[]).append((s,i))
    return idx
def random_match(df,idx,reps=5,seed=1,**kw):
    rng=random.Random(seed); rows=[]
    for _,t in df.iterrows():
        L=idx.get(np.datetime64(t.entry,'D'),[])
        if not L: continue
        for r in range(reps):
            s,i=rng.choice(L)
            x=trade(s,i-1,0,t.run,'spike',e_force=i,stopfrac=t.stopfrac,**kw)
            if x: x['px']=x['px']; rows.append(x)
    return pd.DataFrame(rows)
