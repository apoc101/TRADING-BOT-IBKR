import os; WORK = os.environ.get("RISERS_WORK", "/tmp/risers/")   # scratch folder for intermediate files
import numpy as np, pandas as pd
S="/mnt/project-files/autolab/cache/"
i=np.load(S+"panel-2026-12-16-index.npz", allow_pickle=True)
dates=pd.to_datetime(i["dates"]); syms=np.array(i["symbols"])
sel=np.flatnonzero(dates>=pd.Timestamp("2024-11-01"))
L={k:np.load(S+f"panel-2026-12-16-{k}.npz")["a"][sel[0]:] for k in ("open","high","low","close","volume","rclose")}
d=dates[sel[0]:]
o,h,c,v,rc=L["open"],L["high"],L["close"],L["volume"],L["rclose"]
pc=np.vstack([np.full((1,c.shape[1]),np.nan),c[:-1]]); prc=np.vstack([np.full((1,c.shape[1]),np.nan),rc[:-1]])
adj=rc/c  # raw/adjusted factor
ro=o*adj
dv=v/np.where(adj>0,adj,np.nan)*rc if False else v*c  # adjusted vol x adjusted close = dollars
adv=pd.DataFrame(dv).rolling(20,min_periods=10).median().shift(1).to_numpy()
with np.errstate(invalid="ignore",divide="ignore"):
    rise=h/o-1
m=(rise>=0.10)&(prc>=1)&(dv>=5e5)&(np.asarray(d>=pd.Timestamp("2025-01-02"))[:,None])
t,j=np.nonzero(m)
df=pd.DataFrame({"day":d[t].strftime("%Y-%m-%d"),"symbol":syms[j],"open":o[t,j],"high":h[t,j],"close":c[t,j],"pc":pc[t,j],"raw_pc":prc[t,j],"adj":adj[t,j],"dvol":dv[t,j],"adv":adv[t,j],"rise":rise[t,j]})
df=df[df.symbol!="TJX"]
df.to_parquet(WORK+"stock_days.parquet")
print(len(df), df.day.nunique(), df.groupby("day").size().describe().round(0).to_dict())
print((df.rise>=0.2).sum(), (df.rise>=0.3).sum(), (df.rise>=0.5).sum())
print(df.groupby(pd.cut(df.adv,[0,1e6,5e6,2e7,1e8,1e12])).size())
