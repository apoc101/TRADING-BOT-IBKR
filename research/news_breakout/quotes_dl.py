import os,requests,time,sys,pandas as pd,json
H={'APCA-API-KEY-ID':os.environ['APCA_API_KEY_ID'],'APCA-API-SECRET-KEY':os.environ['APCA_API_SECRET_KEY']}
src,dst,slp=sys.argv[1],sys.argv[2],float(sys.argv[3])
T=pd.read_pickle(src); S=requests.Session()
done=set()
if os.path.exists(dst):
    for l in open(dst): done.add(tuple(json.loads(l)['key']))
f=open(dst,'a')
for r in T.itertuples():
    for which,k in (('e',r.k+1),)+((('x',r.k+1+r.H),) if hasattr(r,'H') else ()):
        key=(str(r.day.date()),r.symbol,int(k))
        if key in done: continue
        t0=(pd.Timestamp(r.day).tz_localize('America/New_York')+pd.Timedelta(minutes=570+k)).tz_convert('UTC')
        p=dict(symbols=r.symbol,start=t0.isoformat(),end=(t0+pd.Timedelta(minutes=3)).isoformat(),limit=1,feed='sip')
        q=None
        for a in range(6):
            try:
                rr=S.get('https://data.alpaca.markets/v2/stocks/quotes',headers=H,params=p,timeout=30)
                if rr.status_code==200:
                    qs=(rr.json().get('quotes') or {}).get(r.symbol) or []; q=qs[0] if qs else {}; break
                time.sleep(6 if rr.status_code==429 else 2)
            except Exception: time.sleep(3)
        if q is None: continue
        f.write(json.dumps(dict(key=key,bp=q.get('bp'),ap=q.get('ap'),bs=q.get('bs'),as_=q.get('as'),t=q.get('t')))+'\n'); f.flush(); done.add(key)
        time.sleep(slp)
print('DONE')
