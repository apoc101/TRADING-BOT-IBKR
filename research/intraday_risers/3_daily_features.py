import os; WORK = os.environ.get("RISERS_WORK", "/tmp/risers/")   # scratch folder for intermediate files
import numpy as np, pandas as pd
S="/mnt/project-files/autolab/cache/"
i=np.load(S+"panel-2026-12-16-index.npz", allow_pickle=True)
dates=pd.to_datetime(i["dates"]); syms=list(i["symbols"])
a=int(np.flatnonzero(dates>=pd.Timestamp("2023-10-01"))[0])
L={k:pd.DataFrame(np.load(S+f"panel-2026-12-16-{k}.npz")["a"][a:],index=dates[a:],columns=syms) for k in ("open","high","close","volume")}
c,o,h,v=L["close"],L["open"],L["high"],L["volume"]
dv=c*v
f={}
f["ret1"]=(c/c.shift(1)-1).shift(1)
f["ret5"]=(c/c.shift(5)-1).shift(1)
f["ret20"]=(c/c.shift(20)-1).shift(1)
f["ret60"]=(c/c.shift(60)-1).shift(1)
f["hi252"]=(c/c.rolling(252,min_periods=120).max()-1).shift(1)
adv=dv.rolling(20,min_periods=10).median()
f["relvol_prev"]=(dv/adv.shift(1)).shift(1)
f["rise_prev"]=(h/o-1).shift(1)
f["vol20"]=(c/c.shift(1)-1).rolling(20,min_periods=10).std().shift(1)
f["rises20"]=((h/o-1)>=0.10).rolling(20,min_periods=5).sum().shift(1)
sd=pd.read_parquet(WORK+"stock_days.parquet")
di=c.index.get_indexer(pd.to_datetime(sd.day)); ci=c.columns.get_indexer(sd.symbol)
for k,x in f.items(): sd[k]=x.to_numpy()[di,ci]
sd.to_parquet(WORK+"stock_days2.parquet"); print(sd.describe().T[["count","mean","50%"]].round(3))
