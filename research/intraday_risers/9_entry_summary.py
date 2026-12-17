import os; WORK = os.environ.get("RISERS_WORK", "/tmp/risers/")   # scratch folder for intermediate files
import numpy as np, pandas as pd
D=WORK+""
df=pd.read_parquet(D+"pattern_trades.parquet")
# overnight leg for P4 from the shared daily panel
S="/mnt/project-files/autolab/cache/"
i=np.load(S+"panel-2026-12-16-index.npz",allow_pickle=True); dates=pd.to_datetime(i["dates"]); syms=list(i["symbols"])
a=int(np.flatnonzero(dates>=pd.Timestamp("2024-12-01"))[0])
op=pd.DataFrame(np.load(S+"panel-2026-12-16-open.npz")["a"][a:],index=dates[a:],columns=syms)
cl=pd.DataFrame(np.load(S+"panel-2026-12-16-close.npz")["a"][a:],index=dates[a:],columns=syms)
on=(op.shift(-1)/cl-1); nd=(cl.shift(-1)/cl-1)
p4=df[df.version=="P4_strong_close"].copy()
di=cl.index.get_indexer(pd.to_datetime(p4.day)); ci=cl.columns.get_indexer(p4.symbol)
x=p4.copy(); x["ret"]=on.to_numpy()[di,ci]; x["version"]="P4_strong_close_to_next_open"
y=p4.copy(); y["ret"]=nd.to_numpy()[di,ci]; y["version"]="P4_strong_close_to_next_close"
df=pd.concat([df[df.version!="P4_strong_close"],x,y]).dropna(subset=["ret"])
df["ret"]=df.ret.clip(-0.5,1.0); df["net"]=df.ret-df.cost
df.to_parquet(D+"pattern_trades2.parquet")
def summ(g):
    d=g.groupby("day").net.mean(); dg=g.groupby("day").ret.mean()
    return pd.Series({"n":len(g),"days":len(d),"gross":100*g.ret.mean(),"cost":100*g.cost.mean(),"net":100*g.net.mean(),"net_dayavg":100*d.mean(),"t":d.mean()/(d.std(ddof=1)/np.sqrt(len(d))),"t_gross":dg.mean()/(dg.std(ddof=1)/np.sqrt(len(dg))),"win":(g.net>0).mean()})
pd.set_option("display.width",250)
df["per"]=np.where(df.day<"2026-03-01","design","holdout")
print(df.groupby(["version","per"]).apply(summ).round(2).to_string())
