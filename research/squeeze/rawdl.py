import os,requests,time,pickle,numpy as np
H={'APCA-API-KEY-ID':os.environ['APCA_API_KEY_ID'],'APCA-API-SECRET-KEY':os.environ['APCA_API_SECRET_KEY']}
ev=pickle.load(open('events_1.0.pkl','rb')); D=pickle.load(open('daily.pkl','rb'))
syms=sorted({e[0] for e in ev})
out={}
def fetch(chunk):
    tok=None; got={s:{} for s in chunk}
    while True:
        p={'symbols':','.join(chunk),'timeframe':'1Day','start':'2016-01-01','end':'2026-12-01T21:00:00Z','adjustment':'raw','feed':'sip','limit':10000}
        if tok: p['page_token']=tok
        for k in range(6):
            r=requests.get('https://data.alpaca.markets/v2/stocks/bars',params=p,headers=H,timeout=60)
            if r.status_code==429: time.sleep(5); continue
            d=r.json(); break
        for s,b in (d.get('bars') or {}).items():
            for x in b: got[s][x['t'][:10]]=x['c']
        tok=d.get('next_page_token')
        if not tok: break
    return got
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(6) as ex:
    for got in ex.map(fetch,[syms[i:i+100] for i in range(0,len(syms),100)]):
        for s in got:
            dd=D[s][0]; out[s]=np.array([got[s].get(str(x),0.0) for x in dd])
        print(len(out),flush=True)
pickle.dump(out,open('rawclose.pkl','wb'))
