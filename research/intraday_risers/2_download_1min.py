import os; WORK = os.environ.get("RISERS_WORK", "/tmp/risers/")   # scratch folder for intermediate files
import os, sys, time, threading, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
OUT="/mnt/project-files/intraday-risers/bars_1min/"; os.makedirs(OUT,exist_ok=True)
URL="https://data.alpaca.markets/v2/stocks/bars"
s=requests.Session()
if os.environ.get("APCA_API_KEY_ID"):
    s.headers["APCA-API-KEY-ID"]=os.environ["APCA_API_KEY_ID"]; s.headers["APCA-API-SECRET-KEY"]=os.environ.get("APCA_API_SECRET_KEY","")
lock=threading.Lock(); last=[0.0]; GAP=60/140
def get(params):
    for a in range(6):
        with lock:
            w=last[0]+GAP-time.time()
            if w>0: time.sleep(w)
            last[0]=time.time()
        try:
            r=s.get(URL,params=params,timeout=60)
            if r.status_code==200: return r.json()
            if r.status_code==429: time.sleep(5+5*a); continue
            print("http",r.status_code,r.text[:200],flush=True); time.sleep(2+2*a)
        except requests.RequestException as e:
            print("err",e,flush=True); time.sleep(3+3*a)
    raise RuntimeError("failed "+str(params)[:200])
def day(d, syms):
    f=OUT+d+".parquet"
    if os.path.exists(f): return 0
    rows=[]
    off=pd.Timestamp(d,tz="America/New_York")
    st=(off+pd.Timedelta(hours=9,minutes=30)).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    en=(off+pd.Timedelta(hours=16)).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    for i in range(0,len(syms),150):
        p={"symbols":",".join(syms[i:i+150]),"timeframe":"1Min","start":st,"end":en,"limit":10000,"adjustment":"raw","feed":"sip"}
        tok=None
        while True:
            if tok: p["page_token"]=tok
            j=get(p)
            for sym,bars in (j.get("bars") or {}).items():
                for b in bars: rows.append((sym,b["t"],b["o"],b["h"],b["l"],b["c"],b["v"],b["n"]))
            tok=j.get("next_page_token")
            if not tok: break
    df=pd.DataFrame(rows,columns=["symbol","t","o","h","l","c","v","n"])
    df["t"]=pd.to_datetime(df["t"],utc=True)
    for k in "ohlc": df[k]=df[k].astype("float32")
    df["v"]=df["v"].astype("float32"); df["n"]=df["n"].astype("int32")
    df.to_parquet(f+".tmp",index=False); os.replace(f+".tmp",f)
    return len(df)
sd=pd.read_parquet(WORK+"stock_days.parquet")
days=sorted(sd.day.unique(), reverse=True)
if len(sys.argv)>1: days=days[:int(sys.argv[1])]
g=sd.groupby("day").symbol.apply(lambda x: sorted(set(x)))
n=0
with ThreadPoolExecutor(4) as ex:
    for k,r in enumerate(ex.map(lambda d: day(d,g[d]), days)):
        n+=r
        if k%20==0: print(k,len(days),n,time.strftime("%H:%M:%S"),flush=True)
print("done",n)
