import os; WORK = os.environ.get("RISERS_WORK", "/tmp/risers/")   # scratch folder for intermediate files
"""Stack every riser stock-day's 1-minute bars into [N, 390] arrays (regular hours, minute 0 = 09:30 New York)."""
import glob, os, numpy as np, pandas as pd
B="/mnt/project-files/intraday-risers/bars_1min/"
sd=pd.read_parquet(WORK+"stock_days2.parquet").reset_index(drop=True)
key={(d,s):i for i,(d,s) in enumerate(zip(sd.day,sd.symbol))}
N=len(sd)
A={k:np.full((N,390),np.nan,"float32") for k in "ohlc"}
V=np.zeros((N,390),"float32"); NT=np.zeros((N,390),"float32")
for f in sorted(glob.glob(B+"*.parquet")):
    day=os.path.basename(f)[:10]
    b=pd.read_parquet(f)
    t=b["t"].dt.tz_convert("America/New_York")
    k=(t.dt.hour*60+t.dt.minute-570).to_numpy()
    ok=(k>=0)&(k<390)
    rows=np.array([key.get((day,s),-1) for s in b["symbol"]])
    ok&=rows>=0
    r,kk=rows[ok],k[ok]
    for c in "ohlc": A[c][r,kk]=b[c].to_numpy()[ok]
    V[r,kk]=b["v"].to_numpy()[ok]; NT[r,kk]=b["n"].to_numpy()[ok]
np.savez(WORK+"arr.npz",o=A["o"],h=A["h"],l=A["l"],c=A["c"],v=V,n=NT)
print("built",N,int(np.isfinite(A["c"]).any(axis=1).sum()))
