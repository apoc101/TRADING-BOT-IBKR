"""Download 10 years of raw 5-minute SIP bars (regular hours) for every symbol; resumable."""
import os, sys, requests, time, threading, shutil, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
H={'APCA-API-KEY-ID':os.environ['APCA_API_KEY_ID'],'APCA-API-SECRET-KEY':os.environ['APCA_API_SECRET_KEY']}
FIRST="SPY IWM AAPL MSFT NVDA AMZN GOOGL META TSLA AMD NFLX AVGO JPM BAC GS XOM CVX WMT COST HD KO PG JNJ PFE UNH V DIS BA CAT INTC CSCO CRM".split()
rest=[s for s in open('symbols.txt').read().split() if s not in FIRST and s!='TJX']
SYMS=FIRST+rest
PER=sys.argv[1]; START,END={'recent':('2024-11-25T00:00:00Z','2026-11-25T00:00:00Z'),'old':('2016-01-01T00:00:00Z','2024-11-25T00:00:00Z')}[PER]
LOCAL='seg/'+PER; KEEP='/mnt/project-files/backtesting-data/raw-alpaca-bars/5min/'+PER+'/'
os.makedirs(LOCAL,exist_ok=True); os.makedirs(KEEP,exist_ok=True)
lock=threading.Lock(); last=[0.0]
def req(sym,p):
    for a in range(10):
        with lock:
            w=0.305-(time.time()-last[0])
            if w>0: time.sleep(w)
            last[0]=time.time()
        try:
            r=requests.get(f'https://data.alpaca.markets/v2/stocks/{sym}/bars',headers=H,params=p,timeout=90)
            if r.status_code==200: return r.json()
            if r.status_code in (400,404,422): return {}
        except Exception: pass
        time.sleep(min(20,1+a*2))
    raise RuntimeError(sym)
def get(sym):
    f=f'{LOCAL}/{sym}.npz'
    if os.path.exists(f) or os.path.exists('bars5/'+sym+'.npz'): return sym,-1
    if os.path.exists(KEEP+sym+'.npz'):
        shutil.copy(KEEP+sym+'.npz',f); return sym,-1
    out=[]; tok=None
    while True:
        p=dict(timeframe='5Min',feed='sip',adjustment='raw',sort='asc',limit=10000,start=START,end=END)
        if tok: p['page_token']=tok
        j=req(sym.replace('-','.'),p); out+=j.get('bars') or []; tok=j.get('next_page_token')
        if not tok: break
    if not out:
        np.savez_compressed(f,date=np.array([],int),bar=np.array([],int),o=[],h=[],l=[],c=[],v=[]); return sym,0
    b=pd.DataFrame(out); ts=pd.to_datetime(b.t,utc=True).dt.tz_convert('America/New_York')
    mins=ts.dt.hour*60+ts.dt.minute; m=(mins>=570)&(mins<960)
    b=b[m]; ts=ts[m]; mins=mins[m]
    np.savez_compressed(f+'.tmp.npz',date=(ts.dt.year*10000+ts.dt.month*100+ts.dt.day).to_numpy(),bar=((mins-570)//5).to_numpy(),
        o=b.o.to_numpy(float),h=b.h.to_numpy(float),l=b.l.to_numpy(float),c=b.c.to_numpy(float),v=b.v.to_numpy(float))
    os.replace(f+'.tmp.npz',f)
    try: shutil.copy(f,KEEP+sym+'.npz')
    except Exception as e: print('copy failed',sym,e,flush=True)
    return sym,len(b)
t0=time.time(); n=0
with ThreadPoolExecutor(6) as ex:
    for s,k in ex.map(get,SYMS):
        n+=1; print(n,len(SYMS),s,k,f'{(time.time()-t0)/60:.1f}min',flush=True)
print('finished',flush=True)
