import os,requests,time,sys,pandas as pd
H={'APCA-API-KEY-ID':os.environ['APCA_API_KEY_ID'],'APCA-API-SECRET-KEY':os.environ['APCA_API_SECRET_KEY']}
g=pd.read_pickle('namedays.pkl'); g=g[(g.adv<5e7)&(g.pc<50)]
os.makedirs('bars',exist_ok=True); S=requests.Session()
for day,x in g.groupby('day'):
    fn=f'bars/{day:%Y-%m-%d}.parquet'
    if os.path.exists(fn): continue
    syms=sorted(x.symbol.unique()); rows=[]
    for i in range(0,len(syms),100):
        tok=None
        while True:
            p=dict(symbols=','.join(syms[i:i+100]),timeframe='1Min',start=f'{day:%Y-%m-%d}T13:30:00Z',end=f'{day:%Y-%m-%d}T21:00:00Z',limit=10000,feed='sip',adjustment='raw')
            if tok: p['page_token']=tok
            for a in range(7):
                try:
                    r=S.get('https://data.alpaca.markets/v2/stocks/bars',headers=H,params=p,timeout=60)
                    if r.status_code==200: break
                    time.sleep(6 if r.status_code==429 else 2)
                except Exception: time.sleep(3)
            else: sys.exit('fail')
            j=r.json()
            for s,b in (j.get('bars') or {}).items(): rows+=[(s,q['t'],q['o'],q['h'],q['l'],q['c'],q['v'],q['n']) for q in b]
            tok=j.get('next_page_token'); time.sleep(0.4)
            if not tok: break
    d=pd.DataFrame(rows,columns=['symbol','t','o','h','l','c','v','n']); d['t']=pd.to_datetime(d.t,utc=True)
    for c in 'ohlc': d[c]=d[c].astype('float32')
    d.to_parquet(fn+'.tmp'); os.rename(fn+'.tmp',fn); print(day.date(),len(syms),len(d),flush=True)
print('DONE',flush=True)
