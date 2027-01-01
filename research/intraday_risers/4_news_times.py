import os; WORK = os.environ.get("RISERS_WORK", "/tmp/risers/")   # scratch folder for intermediate files
"""Per riser stock-day: minutes (relative to 09:30 NY that day) of Alpaca news items and 8-K filings since the prior session's close."""
import glob, numpy as np, pandas as pd
sd=pd.read_parquet(WORK+"stock_days2.parquet").reset_index(drop=True)
S="/mnt/project-files/autolab/cache/"
dates=pd.to_datetime(np.load(S+"panel-2026-12-16-index.npz",allow_pickle=True)["dates"])
prev=dict(zip(dates[1:].strftime("%Y-%m-%d"),dates[:-1].strftime("%Y-%m-%d")))
open_ts=pd.to_datetime(sd.day).dt.tz_localize("America/New_York")+pd.Timedelta(minutes=570)
prev_close=pd.to_datetime(sd.day.map(prev)).dt.tz_localize("America/New_York")+pd.Timedelta(hours=16)
def attach(ev, name, K=12):
    # ev: DataFrame symbol, ts (tz NY)
    ev=ev.sort_values("ts")
    g={s:x.to_numpy() for s,x in ev.groupby("symbol")["ts"]}
    out=np.full((len(sd),K),np.nan,"float32")
    for i,(s,o,p) in enumerate(zip(sd.symbol,open_ts,prev_close)):
        x=g.get(s)
        if x is None: continue
        a,b=np.searchsorted(x,np.datetime64(p.tz_convert("UTC").tz_localize(None))),np.searchsorted(x,np.datetime64((o+pd.Timedelta(minutes=390)).tz_convert("UTC").tz_localize(None)))
        if b>a:
            m=((x[a:b]-np.datetime64(o.tz_convert("UTC").tz_localize(None)))/np.timedelta64(1,"m")).astype("float32")
            out[i,:min(K,len(m))]=m[:K]
    np.save(WORK+f"{name}.npy",out); print(name,int(np.isfinite(out[:,0]).sum()))
rows=[]
for f in sorted(glob.glob("/mnt/project-files/backtesting-data/2026-12-04 news history/alpaca_news/news_*.csv.gz")):
    d=pd.read_csv(f,usecols=["created_at","symbols","headline"])
    d=d[d.symbols.astype(str).str.fullmatch(r"[A-Z.]+")]
    rows.append(d)
nw=pd.concat(rows); nw["ts"]=pd.to_datetime(nw.created_at,utc=True).dt.tz_localize(None); nw=nw.rename(columns={"symbols":"symbol"})
nw.to_parquet(WORK+"news_all.parquet")
attach(nw[["symbol","ts"]],"news_min")
k=pd.read_csv("/root/.cache/autolab/sec/sec_8k.csv.gz" if False else __import__("os").path.expanduser("~/.cache/autolab/sec/sec_8k.csv.gz"),usecols=["ticker","accepted","items"])
k["ts"]=pd.to_datetime(k.accepted,errors="coerce"); k=k.dropna(subset=["ts"]); k=k[k.ts>="2024-12-20"].rename(columns={"ticker":"symbol"})
k.to_parquet(WORK+"k8_all.parquet")
attach(k[["symbol","ts"]],"k8_min",K=4)
